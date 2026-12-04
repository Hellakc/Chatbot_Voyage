
from src.entity_router import extract_request_entities


# Variantes de noms de villes tunisiennes.
TUNISIAN_CITY_ALIASES = {
    "tunis": "Tunisie",
    "tunisia": "Tunisie",
    "tunisie": "Tunisie",
    "تونس": "Tunisie",
    "tounes": "Tunisie",
    "touns": "Tunisie",
    "sousse": "Tunisie",
    "soussa": "Tunisie",
    "سوسة": "Tunisie",
}


# Base de connaissances gastronomiques vérifiées.
TUNISIAN_DISHES = {
    "en": [
        ("Brik", "A thin pastry sheet filled commonly with egg, tuna or potato, then fried."),
        ("Lablabi", "A chickpea soup served with pieces of bread, garlic, cumin and olive oil."),
        ("Tunisian couscous", "Steamed semolina served with a spicy sauce, vegetables and meat or fish."),
        ("Ojja", "A tomato and pepper-based dish cooked with eggs, sometimes with merguez."),
        ("Kafteji", "A mixture of fried vegetables, commonly potatoes, peppers, pumpkin and courgettes, chopped and seasoned."),
        ("Mlawi", "A traditional Tunisian flatbread, often served with savoury fillings."),
        ("Bambalouni", "A ring-shaped fried dough pastry, often covered with sugar.")
    ],

    "fr": [
        ("Brik", "Une fine feuille de malsouka garnie généralement d'un œuf, de thon ou de pommes de terre, puis frite."),
        ("Lablabi", "Une soupe de pois chiches servie avec du pain, de l'ail, du cumin et de l'huile d'olive."),
        ("Couscous tunisien", "De la semoule accompagnée d'une sauce épicée, de légumes et de viande ou de poisson."),
        ("Ojja", "Un plat à base de tomates, de poivrons et d'épices, avec des œufs et parfois des merguez."),
        ("Kafteji", "Un mélange de légumes frits, notamment des pommes de terre, des poivrons, du potiron et des courgettes, hachés et assaisonnés."),
        ("Mlawi", "Un pain plat tunisien traditionnel, souvent garni d'ingrédients salés."),
        ("Bambalouni", "Un beignet en forme d'anneau, généralement saupoudré de sucre.")
    ],

    "ar": [
        ("البريك", "ورقة رقيقة من الملسوقة محشوة عادة بالبيض أو التونة أو البطاطا، ثم تُقلى."),
        ("اللبلابي", "حساء من الحمص يُقدّم مع قطع الخبز والثوم والكمون وزيت الزيتون."),
        ("الكسكسي التونسي", "سميد مطهو على البخار يُقدّم مع صلصة متبّلة وخضروات ولحم أو سمك."),
        ("العجة", "طبق من الطماطم والفلفل والتوابل مع البيض، وأحياناً مع النقانق التونسية."),
        ("الكفتاجي", "خليط من الخضروات المقلية مثل البطاطا والفلفل واليقطين والكوسة، تُقطّع وتُتبّل."),
        ("الملاوي", "خبز تونسي تقليدي مسطّح، يُقدّم غالباً مع حشوات مالحة."),
        ("البمبالوني", "عجين مقلي على شكل حلقة، يُغطّى غالباً بالسكر.")
    ],

    "arabizi": [
        ("Brik", "War9a malsou9a m7achya bel 3adhma, thon wala batata, w ba3d tet9la."),
        ("Lablabi", "Chorba 7ommos tet9addem m3a khobz, thoum, kamoun w zit zitouna."),
        ("Couscous tounsi", "Kesksou m3ah salsa 7arra, khodhra w l7am wala 7out."),
        ("Ojja", "Teb9a b tomate, felfel, tawabel w 3adhma, w sa3at merguez."),
        ("Kafteji", "Khalta khodhra ma9liya, kif batata, felfel, 9ra3 w courgette, ma9tou3a w mtabel."),
        ("Mlawi", "Khobz tounsi mberem, yet3abba ghaleban b 7ajet mal7a."),
        ("Bambalouni", "3jin ma9li 3la chkel 7al9a, yetghatta ghaleban bel sokker.")
    ]
}


NO_LOCATION_MESSAGES = {
    "en": "Which city or destination would you like to discover the local gastronomy of?",
    "fr": "Quelle ville ou destination souhaitez-vous découvrir à travers sa gastronomie ?",
    "ar": "ما هي المدينة أو الوجهة التي تريد اكتشاف أطباقها التقليدية؟",
    "arabizi": "Fi anehou mdina t7eb tektechef el makla ett9lidiya mte3ha?"
}


UNSUPPORTED_LOCATION_MESSAGES = {
    "en": "I don't have a verified gastronomy guide for this destination yet.",
    "fr": "Je ne dispose pas encore d'un guide gastronomique vérifié pour cette destination.",
    "ar": "ليست لدي حالياً معلومات موثوقة عن الأطباق التقليدية لهذه الوجهة.",
    "arabizi": "Mazelt ma 3andich ma3loumet mawthou9a 3la el makla ett9lidiya mta3 el blasa hedhi."
}


INTRODUCTIONS = {
    "en": "Here are some traditional Tunisian dishes you can try:",
    "fr": "Voici quelques plats traditionnels tunisiens à découvrir :",
    "ar": "إليك بعض الأطباق التونسية التقليدية التي يمكنك تجربتها:",
    "arabizi": "Hedhouma chwaya men el mekla ettounsiya ett9lidiya elli tnajem tjareb'ha:"
}


def normalize_gastronomy_location(location):
    if not location:
        return None

    cleaned = location.strip()
    return TUNISIAN_CITY_ALIASES.get(cleaned.lower())


def generate_gastronomy_answer(location, language="en"):
    normalized_location = normalize_gastronomy_location(location)

    if normalized_location is None:
        return UNSUPPORTED_LOCATION_MESSAGES.get(
            language, UNSUPPORTED_LOCATION_MESSAGES["en"]
        )

    dishes = TUNISIAN_DISHES.get(language, TUNISIAN_DISHES["en"])

    lines = [
        INTRODUCTIONS.get(language, INTRODUCTIONS["en"]),
        ""
    ]

    for index, (name, description) in enumerate(dishes[:5], start=1):
        lines.append(f"{index}. {name} : {description}")

    return "\n".join(lines)


def process_gastronomy(user_message, language="en"):
    entities = extract_request_entities(
        user_message,
        intent="gastronomy",
        language=language
    )

    location = (
        entities.get("location")
        or entities.get("destination")
    )

    if not location:
        return {
            "intent": "gastronomy",
            "location": None,
            "entities": entities,
            "answer": NO_LOCATION_MESSAGES.get(
                language, NO_LOCATION_MESSAGES["en"]
            )
        }

    answer = generate_gastronomy_answer(location, language)

    return {
        "intent": "gastronomy",
        "location": location,
        "entities": entities,
        "answer": answer
    }


if __name__ == "__main__":
    tests = [
        ("What traditional food should I try in Tunis?", "en"),
        ("Quels plats traditionnels goûter à Tunis ?", "fr"),
        ("ما هي الأكلات التقليدية التي يجب أن أجربها في تونس؟", "ar"),
        ("Chnowa najem nakel fi Tounes?", "arabizi")
    ]

    for message, language in tests:
        print("\n" + "=" * 50)
        print("MESSAGE:", message)
        result = process_gastronomy(message, language)
        print("LOCATION:", result.get("location"))
        print("ANSWER:\n", result.get("answer"))
