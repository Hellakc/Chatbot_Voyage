
from pathlib import Path
import hashlib
import json
import re
import unicodedata
import urllib.request
import urllib.error

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


# ==================================================
# 1. CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

KNOWLEDGE_FILE = BASE_DIR / "data" / "reservation_knowledge.txt"
INDEX_DIR = Path("C:/travel_chatbot_faiss/reservation_faiss")

EMBEDDING_MODEL = (
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

TOP_K = 6

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2:1b"
OLLAMA_TIMEOUT = 120


# ==================================================
# 2. LOAD EMBEDDING MODEL
# ==================================================

print("Loading multilingual embedding model...")

embedding_model = SentenceTransformer(EMBEDDING_MODEL)


# ==================================================
# 3. LOAD KNOWLEDGE BASE
# ==================================================

def load_knowledge():
    if not KNOWLEDGE_FILE.exists():
        raise FileNotFoundError(
            f"Knowledge file not found: {KNOWLEDGE_FILE}"
        )

    return KNOWLEDGE_FILE.read_text(encoding="utf-8")


def get_knowledge_hash(text):
    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


# ==================================================
# 4. TEXT NORMALIZATION
# ==================================================

def normalize_text(text):
    text = str(text).lower().strip()

    text = unicodedata.normalize("NFD", text)

    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Mn"
    )

    text = re.sub(r"[^a-z0-9]+", " ", text)

    return re.sub(r"\s+", " ", text).strip()


# ==================================================
# 5. SPLIT DOCUMENT INTO CHUNKS
# ==================================================


def split_into_chunks(text):

    paragraphs = [
        paragraph.strip()
        for paragraph in text.split("\n\n")
        if paragraph.strip()
    ]

    # Attach catalog headings to their corresponding details.
    merged_paragraphs = []
    i = 0

    while i < len(paragraphs):

        current = paragraphs[i]

        if re.fullmatch(
            r"(FLIGHT F\d+|HOTEL H\d+|PACKAGE P\d+|CAR C\d+)",
            current,
            re.IGNORECASE
        ) and i + 1 < len(paragraphs):

            current = current + "\n" + paragraphs[i + 1]
            i += 1

        merged_paragraphs.append(current)
        i += 1

    chunks = []

    for paragraph in merged_paragraphs:

        if len(paragraph) <= 700:
            chunks.append(paragraph)
            continue

        sentences = (
            paragraph.replace("? ", "?\n")
            .replace(". ", ".\n")
            .splitlines()
        )

        current_chunk = ""

        for sentence in sentences:

            sentence = sentence.strip()

            if not sentence:
                continue

            if len(current_chunk) + len(sentence) > 700:

                if current_chunk:
                    chunks.append(current_chunk.strip())

                current_chunk = sentence

            else:
                current_chunk += " " + sentence

        if current_chunk:
            chunks.append(current_chunk.strip())

    return chunks



# ==================================================
# 6. GENERATE EMBEDDINGS
# ==================================================

def generate_embeddings(chunks):
    embeddings = embedding_model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return np.asarray(embeddings, dtype="float32")


# ==================================================
# 7. BUILD FAISS INDEX
# ==================================================

def build_index():

    print("\nLoading knowledge document...")

    document = load_knowledge()
    chunks = split_into_chunks(document)

    if not chunks:
        raise ValueError("No chunks were generated.")

    print(f"Number of chunks: {len(chunks)}")
    print("\nGenerating embeddings...")

    embeddings = generate_embeddings(chunks)

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)

    INDEX_DIR.mkdir(parents=True, exist_ok=True)

    index_path = INDEX_DIR / "reservation.index"
    metadata_path = INDEX_DIR / "metadata.json"

    faiss.write_index(index, str(index_path))

    metadata = {
        "chunks": chunks,
        "embedding_model": EMBEDDING_MODEL,
        "knowledge_hash": get_knowledge_hash(document),
        "number_of_chunks": len(chunks)
    }

    with open(metadata_path, "w", encoding="utf-8") as file:
        json.dump(
            metadata,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\nFAISS index created successfully.")
    print(f"Saved at: {INDEX_DIR}")

    return index, chunks


# ==================================================
# 8. LOAD OR REBUILD INDEX
# ==================================================

def load_index():

    index_path = INDEX_DIR / "reservation.index"
    metadata_path = INDEX_DIR / "metadata.json"

    if not index_path.exists() or not metadata_path.exists():
        print("Index not found. Building a new index...")
        return build_index()

    current_document = load_knowledge()
    current_hash = get_knowledge_hash(current_document)

    try:
        with open(metadata_path, "r", encoding="utf-8") as file:
            metadata = json.load(file)

        if metadata.get("embedding_model") != EMBEDDING_MODEL:
            print("Embedding model changed. Rebuilding index...")
            return build_index()

        if metadata.get("knowledge_hash") != current_hash:
            print("Knowledge document changed. Rebuilding index...")
            return build_index()

        index = faiss.read_index(str(index_path))
        chunks = metadata["chunks"]

        if index.ntotal != len(chunks):
            print("Index and metadata are inconsistent. Rebuilding...")
            return build_index()

        return index, chunks

    except (OSError, ValueError, KeyError, json.JSONDecodeError):
        print("Invalid index or metadata. Rebuilding...")
        return build_index()


# ==================================================
# 9. EXTRACT STRUCTURED INFORMATION
# ==================================================

def extract_structured_value(question, label):

    pattern = rf"(?im)^\s*{re.escape(label)}\s*:\s*(.+?)\s*$"

    match = re.search(pattern, question)

    if match:
        return match.group(1).strip()

    return None


def extract_route(question):

    origin = extract_structured_value(
        question,
        "Departure city"
    )

    destination = extract_structured_value(
        question,
        "Destination city"
    )

    return origin, destination



def extract_reservation_type(question):

    value = extract_structured_value(
        question,
        "Reservation type"
    )

    if not value:
        return None

    reservation_type = normalize_text(value)

    # Harmonisation des catégories avec le catalogue RAG.
    aliases = {
        "travel package": "package",
        "travel packages": "package",
        "car rental": "car rental",
    }

    return aliases.get(reservation_type, reservation_type)


# ==================================================
# 10. FILTER BY RESERVATION TYPE
# ==================================================

def filter_documents_by_type(documents, reservation_type):

    if not reservation_type:
        return documents

    type_patterns = {
        "flight": r"\bFLIGHT\s+F\d+\b",
        "hotel": r"\bHOTEL\s+H\d+\b",
        "package": r"\bPACKAGE\s+P\d+\b",
        "car rental": r"\bCAR\s+C\d+\b"
    }

    pattern = type_patterns.get(reservation_type)

    if not pattern:
        return documents

    return [
        document
        for document in documents
        if re.search(pattern, document["text"], re.IGNORECASE)
    ]


# ==================================================
# 11. FILTER BY DEPARTURE AND DESTINATION
# ==================================================

def filter_documents_by_route(documents, origin, destination):

    if not origin and not destination:
        return documents

    filtered = []

    normalized_origin = normalize_text(origin) if origin else None

    normalized_destination = (
        normalize_text(destination) if destination else None
    )

    for document in documents:

        normalized_document = normalize_text(document["text"])

        origin_found = (
            not normalized_origin
            or normalized_origin in normalized_document
        )

        destination_found = (
            not normalized_destination
            or normalized_destination in normalized_document
        )

        if origin_found and destination_found:
            filtered.append(document)

    return filtered


# ==================================================
# 12. SEMANTIC SEARCH + FILTERING
# ==================================================

def retrieve_documents(question, top_k=TOP_K):

    index, chunks = load_index()

    if not chunks:
        return []

    question_embedding = embedding_model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    question_embedding = np.asarray(
        question_embedding,
        dtype="float32"
    )

    # Search all chunks before applying the filters.
    scores, indices = index.search(
        question_embedding,
        len(chunks)
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        results.append({
            "text": chunks[idx],
            "score": float(score)
        })

    reservation_type = extract_reservation_type(question)

    # First filter: reservation category.
    filtered_results = filter_documents_by_type(
        results,
        reservation_type
    )

    # Second filter: departure and destination.
    origin, destination = extract_route(question)

    filtered_results = filter_documents_by_route(
        filtered_results,
        origin,
        destination
    )

    if (origin or destination or reservation_type) and not filtered_results:
        return []

    return filtered_results[:top_k]


# ==================================================
# 13. EXTRACT FLIGHT DETAILS
# ==================================================

def extract_flight_details(document):

    patterns = {
        "id": r"FLIGHT\s+(F\d+)",
        "airline": r"Airline:\s*(.+)",
        "flight_number": r"Flight number:\s*(.+)",
        "departure": r"Departure:\s*(.+)",
        "destination": r"Destination:\s*(.+)",
        "departure_time": r"Departure time:\s*(.+)",
        "arrival_time": r"Arrival time:\s*(.+)",
        "duration": r"Duration:\s*(.+)",
        "price": r"Price:\s*(.+)",
        "travel_class": r"Class:\s*(.+)",
        "baggage": r"Baggage:\s*(.+)",
        "availability": r"Availability:\s*(.+)"
    }

    details = {}

    for key, pattern in patterns.items():

        match = re.search(
            pattern,
            document,
            re.IGNORECASE
        )

        if match:
            details[key] = match.group(1).strip()

    required_fields = [
        "id",
        "airline",
        "flight_number",
        "departure",
        "destination",
        "departure_time",
        "arrival_time",
        "duration",
        "price",
        "travel_class",
        "baggage"
    ]

    if not all(field in details for field in required_fields):
        return None

    return details


# ==================================================
# 14. FORMAT FLIGHTS IN A STRUCTURED ANSWER
# ==================================================

def format_flight_answer(question, retrieved_documents, language="en"):

    translations = {
        "fr": {
            "title": "Voici les vols correspondants dans notre catalogue fictif :",
            "airline": "Compagnie",
            "number": "Numéro du vol",
            "departure": "Départ",
            "destination": "Destination",
            "departure_time": "Heure de départ",
            "arrival_time": "Heure d'arrivée",
            "duration": "Durée",
            "price": "Prix indicatif par personne",
            "class": "Classe",
            "baggage": "Bagages",
            "availability": "Disponibilité",
            "notice": "Attention : ces tarifs et disponibilités sont simulés. Aucune réservation réelle n'est effectuée.",
            "none": "Aucun vol correspondant n'a été trouvé dans notre catalogue fictif."
        },
        "en": {
            "title": "Here are the matching flights in our fictional catalog:",
            "airline": "Airline",
            "number": "Flight number",
            "departure": "Departure",
            "destination": "Destination",
            "departure_time": "Departure time",
            "arrival_time": "Arrival time",
            "duration": "Duration",
            "price": "Indicative price per passenger",
            "class": "Class",
            "baggage": "Baggage",
            "availability": "Availability",
            "notice": "Notice: prices and availability are simulated. No real reservation is made.",
            "none": "No matching flight was found in our fictional catalog."
        },
        "ar": {
            "title": "إليك الرحلات المطابقة في دليلنا الافتراضي:",
            "airline": "شركة الطيران",
            "number": "رقم الرحلة",
            "departure": "المغادرة",
            "destination": "الوجهة",
            "departure_time": "وقت المغادرة",
            "arrival_time": "وقت الوصول",
            "duration": "المدة",
            "price": "السعر التقريبي للشخص",
            "class": "الدرجة",
            "baggage": "الأمتعة",
            "availability": "التوفر",
            "notice": "ملاحظة: الأسعار والتوفر افتراضيان. لم يتم إجراء أي حجز حقيقي.",
            "none": "لم يتم العثور على رحلة مطابقة في دليلنا الافتراضي."
        },
        "arabizi": {
            "title": "Hedhom el vols elli yetbe9ou m3a talabek fil catalogue fictif:",
            "airline": "Compagnie",
            "number": "Numéro mta3 el vol",
            "departure": "Men",
            "destination": "L",
            "departure_time": "Wakt el départ",
            "arrival_time": "Wakt el arrivée",
            "duration": "El durée",
            "price": "Prix ta9ribi lel personne",
            "class": "Classe",
            "baggage": "Bagages",
            "availability": "Disponibilité",
            "notice": "Moula7dha: les prix w disponibilité simulés. Ma fama 7atta réservation réelle.",
            "none": "Mal9inech vol yetbe9a m3a talabek fil catalogue fictif."
        }
    }

    labels = translations.get(language, translations["en"])

    flights = []

    for document in retrieved_documents:

        details = extract_flight_details(document["text"])

        if details:
            flights.append(details)

    if not flights:
        return labels["none"]

    # Avoid displaying the same flight twice.
    unique_flights = {}

    for flight in flights:
        unique_flights[flight["id"]] = flight

    flights = list(unique_flights.values())

    origin, destination = extract_route(question)

    # Additional safety check on the extracted flight details.
    if origin:
        flights = [
            flight for flight in flights
            if normalize_text(origin)
            in normalize_text(flight["departure"])
        ]

    if destination:
        flights = [
            flight for flight in flights
            if normalize_text(destination)
            in normalize_text(flight["destination"])
        ]

    if not flights:
        return labels["none"]

    lines = [labels["title"]]

    for index, flight in enumerate(flights, start=1):

        lines.append("")
        lines.append(f"**Vol {index} — {flight['id']}**")
        lines.append(
            f"- {labels['airline']} : {flight['airline']}"
        )
        lines.append(
            f"- {labels['number']} : {flight['flight_number']}"
        )
        lines.append(
            f"- {labels['departure']} : {flight['departure']}"
        )
        lines.append(
            f"- {labels['destination']} : {flight['destination']}"
        )
        lines.append(
            f"- {labels['departure_time']} : {flight['departure_time']}"
        )
        lines.append(
            f"- {labels['arrival_time']} : {flight['arrival_time']}"
        )
        lines.append(
            f"- {labels['duration']} : {flight['duration']}"
        )
        lines.append(
            f"- {labels['price']} : {flight['price']}"
        )
        lines.append(
            f"- {labels['class']} : {flight['travel_class']}"
        )
        lines.append(
            f"- {labels['baggage']} : {flight['baggage']}"
        )

        if flight.get("availability"):
            lines.append(
                f"- {labels['availability']} : {flight['availability']}"
            )

    lines.append("")
    lines.append(labels["notice"])

    return "\n".join(lines)


# ==================================================
# 15. GENERATE ANSWER WITH OLLAMA
# ==================================================

def generate_answer(question, retrieved_documents, language="en"):

    messages = {
        "en": "I could not find matching information in the reservation catalog.",
        "fr": "Je n'ai pas trouvé d'informations correspondantes dans le catalogue de réservation.",
        "ar": "لم أجد معلومات مطابقة في دليل الحجوزات.",
        "arabizi": "Mal9itech ma3loumet tetbe9 fil catalogue mta3 el reservation."
    }

    if not retrieved_documents:
        return messages.get(language, messages["en"])

    context = "\n\n".join(
        item["text"] for item in retrieved_documents
    )

    languages = {
        "en": "English",
        "fr": "French",
        "ar": "Arabic",
        "arabizi": "Tunisian Arabic written in Latin characters"
    }

    response_language = languages.get(language, "English")

    prompt = f"""
You are a reservation assistant for DreamTravel Tunisia.

Your task is to answer the user's reservation request.

STRICT RULES:

1. Answer only in {response_language}.
2. Use only the KNOWLEDGE CONTEXT and STRUCTURED INFORMATION.
3. The structured information extracted by Python is authoritative.
4. Use normalized dates exactly as provided.
5. Do not recalculate relative dates.
6. Only mention services present in the context.
7. Respect the departure city and destination provided by Python.
8. Never invent prices, schedules, airlines or services.
9. The catalog is fictional and simulated.
10. Never claim that a real reservation has been made.
11. Never claim that real-time availability has been checked.
12. Be concise and easy to understand.
13. If information is missing from the context, say so clearly.
14. Do not repeat the user's question.
15. Do not ask for information already provided.

KNOWLEDGE CONTEXT:
{context}

STRUCTURED INFORMATION:
{question}

Write a concise answer in {response_language}.
Answer:
"""

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0,
            "num_predict": 250,
            "num_ctx": 4096
        }
    }

    data = json.dumps(
        payload,
        ensure_ascii=False
    ).encode("utf-8")

    request = urllib.request.Request(
        OLLAMA_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:

        with urllib.request.urlopen(
            request,
            timeout=OLLAMA_TIMEOUT
        ) as response:

            result = json.loads(
                response.read().decode("utf-8")
            )

        answer = result.get("response", "").strip()

        if not answer:
            return messages.get(language, messages["en"])

        return answer

    except urllib.error.HTTPError as error:
        return f"Ollama HTTP error: {error.code}"

    except urllib.error.URLError as error:
        return (
            "The local language model is unavailable. "
            "Please check that Ollama is running. "
            f"Technical detail: {error}"
        )

    except TimeoutError:
        return "The response took too long. Please try again."

    except Exception as error:
        return f"An error occurred during generation: {error}"


# ==================================================
# 16. COMPLETE RAG PIPELINE
# ==================================================

def answer_with_rag(question, top_k=TOP_K, language="en"):

    documents = retrieve_documents(
        question,
        top_k=top_k
    )

    reservation_type = extract_reservation_type(question)

    # For flights, Python generates the final answer from
    # the retrieved catalog records. This avoids incorrect
    # or incomplete flight details generated by the LLM.
    if reservation_type == "flight":

        answer = format_flight_answer(
            question,
            documents,
            language=language
        )

    else:

        answer = generate_answer(
            question,
            documents,
            language=language
        )

    return {
        "question": question,
        "retrieved_documents": documents,
        "answer": answer
    }


# ==================================================
# 17. TEST RETRIEVAL
# ==================================================

if __name__ == "__main__":

    question = (
        "Reservation type: flight.\n"
        "Departure city: Tunis.\n"
        "Destination city: Paris.\n"
        "Departure date: 2026-12-03.\n"
        "Number of travelers: 2."
    )

    result = answer_with_rag(
        question,
        language="fr"
    )

    print("\nQuestion:")
    print(question)

    print("\nRetrieved passages:")

    for i, document in enumerate(
        result["retrieved_documents"],
        start=1
    ):
        print(f"\nPassage {i}")
        print("Score:", round(document["score"], 4))
        print(document["text"])

    print("\nFinal answer:")
    print(result["answer"])
