
from src.entity_router import extract_request_entities
from src.weather_api import (
    get_weather_data,
    get_weather_description
)


# ============================================================
# 1. Normalisation des noms de villes
# ============================================================

CITY_ALIASES = {
    # Tunisie
    "tunis": "Tunis",
    "tounes": "Tunis",
    "touns": "Tunis",
    "tunisia": "Tunis",
    "tunisie": "Tunis",
    "تونس": "Tunis",

    "sousse": "Sousse",
    "soussa": "Sousse",
    "سوسة": "Sousse",

    "djerba": "Djerba",
    "جربة": "Djerba",

    "zarzis": "Zarzis",
    "جرجيس": "Zarzis",

    # Autres villes
    "paris": "Paris",
    "باريس": "Paris",

    "rome": "Rome",
    "روما": "Rome",

    "london": "London",
    "لندن": "London",

    "istanbul": "Istanbul",
    "إسطنبول": "Istanbul",
    "اسطنبول": "Istanbul"
}


def normalize_city(location):
    """Convertit les noms connus vers leur forme standard."""

    if not location:
        return None

    cleaned = location.strip().lower()

    return CITY_ALIASES.get(cleaned, location.strip())


# ============================================================
# 2. Recherche de secours d'une ville dans le message
# ============================================================

def find_city_fallback(message):
    """
    Recherche directement une ville connue dans le message
    lorsque GLiNER extrait une mauvaise entité.
    """

    text = message.lower()

    # Pour les villes écrites en alphabet latin,
    # on utilise des limites de mots.
    for city_key, city_value in CITY_ALIASES.items():

        if city_key.isascii():

            import re

            pattern = r"\b" + re.escape(city_key) + r"\b"

            if re.search(pattern, text):
                return city_value

        else:
            # Pour les villes écrites en arabe
            if city_key in text:
                return city_value

    return None


# ============================================================
# 3. Traitement de la demande météo
# ============================================================

def process_weather(message, language="en"):

    # Extraction des entités
    entities = extract_request_entities(
        message,
        intent="weather",
        language=language
    )

    location = (
        entities.get("location")
        or entities.get("destination")
    )

    # Normalisation du nom de ville extrait
    if location:
        normalized_location = normalize_city(location)

        # Si GLiNER a extrait une mauvaise ville,
        # recherche d'une ville connue dans le message.
        if normalized_location == location.strip():
            fallback_city = find_city_fallback(message)

            if fallback_city:
                location = fallback_city
        else:
            location = normalized_location

    else:
        # Si aucune ville n'a été extraite par GLiNER
        location = find_city_fallback(message)

    # Gestion du cas où aucune ville n'est trouvée
    if not location:

        messages = {
            "en": "Which city would you like to know the weather for?",
            "fr": "Pour quelle ville souhaitez-vous connaître la météo ?",
            "ar": "في أي مدينة تريد معرفة حالة الطقس؟",
            "arabizi": "Fi anehou mdina t7eb ta3ref el meteo?"
        }

        return {
            "intent": "weather",
            "location": None,
            "answer": messages.get(language, messages["en"])
        }

    # Normalisation finale
    location = normalize_city(location)

    try:

        # Récupération des données météo depuis Open-Meteo
        data = get_weather_data(location)

        if data is None:

            messages = {
                "en": f"I couldn't find weather information for {location}.",
                "fr": f"Je n'ai pas trouvé de données météo pour {location}.",
                "ar": f"لم أجد معلومات عن الطقس في {location}.",
                "arabizi": f"Ma l9itech ma3loumet meteo 3la {location}."
            }

            return {
                "intent": "weather",
                "location": location,
                "answer": messages.get(language, messages["en"])
            }

        # Données météo actuelles
        current = data["current"]

        description = get_weather_description(
            current["weather_code"],
            language
        )

        city_name = data["city"]
        country = data["country"]

        # ====================================================
        # 4. Construction de la réponse en français
        # ====================================================

        if language == "fr":

            answer = (
                f"Météo actuelle à {city_name}, {country} :\n"
                f"- Conditions : {description}\n"
                f"- Température : {current['temperature']} °C\n"
                f"- Température ressentie : {current['feels_like']} °C\n"
                f"- Humidité : {current['humidity']} %\n"
                f"- Vent : {current['wind_speed']} km/h\n"
                f"- Précipitations : {current['precipitation']} mm\n\n"
                "Prévisions pour les 3 jours :\n"
            )

            for day in data["forecast"]:

                day_description = get_weather_description(
                    day["weather_code"],
                    language
                )

                answer += (
                    f"\n{day['date']} : {day_description}, "
                    f"min {day['temperature_min']} °C, "
                    f"max {day['temperature_max']} °C, "
                    f"probabilité de pluie "
                    f"{day['precipitation_probability']} %."
                )

        # ====================================================
        # 5. Construction de la réponse en arabe
        # ====================================================

        elif language == "ar":

            answer = (
                f"حالة الطقس الحالية في {city_name}، {country}:\n"
                f"- الحالة: {description}\n"
                f"- درجة الحرارة: {current['temperature']} °C\n"
                f"- الحرارة المحسوسة: {current['feels_like']} °C\n"
                f"- الرطوبة: {current['humidity']} %\n"
                f"- سرعة الرياح: {current['wind_speed']} كم/س\n"
                f"- التساقطات: {current['precipitation']} مم\n\n"
                "توقعات الطقس للأيام الثلاثة القادمة:\n"
            )

            for day in data["forecast"]:

                day_description = get_weather_description(
                    day["weather_code"],
                    language
                )

                answer += (
                    f"\n{day['date']}: {day_description}, "
                    f"الحرارة الدنيا {day['temperature_min']} °C، "
                    f"والقصوى {day['temperature_max']} °C، "
                    f"احتمال الأمطار "
                    f"{day['precipitation_probability']} %."
                )

        # ====================================================
        # 6. Construction de la réponse en Arabizi
        # ====================================================

        elif language == "arabizi":

            answer = (
                f"El meteo taw fi {city_name}, {country}:\n"
                f"- El jaw: {description}\n"
                f"- Temperature: {current['temperature']} °C\n"
                f"- Temperature ressentie: {current['feels_like']} °C\n"
                f"- Humidity: {current['humidity']} %\n"
                f"- Ri7: {current['wind_speed']} km/h\n"
                f"- Chta: {current['precipitation']} mm\n"
            )

            answer += "\nForecast mta3 3 ayam:\n"

            for day in data["forecast"]:

                day_description = get_weather_description(
                    day["weather_code"],
                    language
                )

                answer += (
                    f"\n{day['date']}: {day_description}, "
                    f"min {day['temperature_min']} °C, "
                    f"max {day['temperature_max']} °C, "
                    f"probabilité chta "
                    f"{day['precipitation_probability']} %."
                )

        # ====================================================
        # 7. Construction de la réponse en anglais
        # ====================================================

        else:

            answer = (
                f"Current weather in {city_name}, {country}:\n"
                f"- Conditions: {description}\n"
                f"- Temperature: {current['temperature']} °C\n"
                f"- Feels like: {current['feels_like']} °C\n"
                f"- Humidity: {current['humidity']} %\n"
                f"- Wind speed: {current['wind_speed']} km/h\n"
                f"- Precipitation: {current['precipitation']} mm\n\n"
                "Weather forecast for the next 3 days:\n"
            )

            for day in data["forecast"]:

                day_description = get_weather_description(
                    day["weather_code"],
                    language
                )

                answer += (
                    f"\n{day['date']}: {day_description}, "
                    f"minimum {day['temperature_min']} °C, "
                    f"maximum {day['temperature_max']} °C, "
                    f"rain probability "
                    f"{day['precipitation_probability']} %."
                )

        # Résultat final
        return {
            "intent": "weather",
            "location": city_name,
            "weather_data": data,
            "answer": answer
        }

    except Exception as error:

        messages = {
            "en": "Sorry, I couldn't retrieve the weather information. Please try again.",
            "fr": "Désolé, impossible de récupérer les informations météo. Veuillez réessayer.",
            "ar": "عذراً، تعذر الحصول على معلومات الطقس. حاول مرة أخرى.",
            "arabizi": "Smahni, ma najamtech njib ma3loumet el meteo. 3awed 7awel."
        }

        return {
            "intent": "weather",
            "location": location,
            "answer": messages.get(language, messages["en"]),
            "error": str(error)
        }


# ============================================================
# 8. Tests
# ============================================================

if __name__ == "__main__":

    test_messages = [
        ("What is the weather in Paris?", "en"),
        ("Quelle est la météo à Tunis ?", "fr"),
        ("كيف سيكون الطقس غدا في باريس؟", "ar"),
        ("Chnowa el meteo fi Tounes?", "arabizi")
    ]

    for message, language in test_messages:

        print("\n" + "=" * 50)
        print("MESSAGE:", message)

        result = process_weather(message, language)

        print("LOCATION:", result.get("location"))
        print("ANSWER:", result.get("answer"))

        if result.get("error"):
            print("ERROR:", result["error"])
