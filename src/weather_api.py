
import json
import urllib.parse
import urllib.request
import urllib.error


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


WEATHER_CODES = {
    0: {
        "en": "Clear sky",
        "fr": "Ciel dégagé",
        "ar": "سماء صافية"
    },
    1: {
        "en": "Mainly clear",
        "fr": "Généralement dégagé",
        "ar": "صافٍ غالباً"
    },
    2: {
        "en": "Partly cloudy",
        "fr": "Partiellement nuageux",
        "ar": "غائم جزئياً"
    },
    3: {
        "en": "Overcast",
        "fr": "Couvert",
        "ar": "غائم"
    },
    45: {
        "en": "Fog",
        "fr": "Brouillard",
        "ar": "ضباب"
    },
    48: {
        "en": "Depositing rime fog",
        "fr": "Brouillard givrant",
        "ar": "ضباب متجمد"
    },
    51: {
        "en": "Light drizzle",
        "fr": "Bruine légère",
        "ar": "رذاذ خفيف"
    },
    53: {
        "en": "Moderate drizzle",
        "fr": "Bruine modérée",
        "ar": "رذاذ متوسط"
    },
    55: {
        "en": "Dense drizzle",
        "fr": "Bruine forte",
        "ar": "رذاذ كثيف"
    },
    61: {
        "en": "Slight rain",
        "fr": "Pluie légère",
        "ar": "أمطار خفيفة"
    },
    63: {
        "en": "Moderate rain",
        "fr": "Pluie modérée",
        "ar": "أمطار متوسطة"
    },
    65: {
        "en": "Heavy rain",
        "fr": "Pluie forte",
        "ar": "أمطار غزيرة"
    },
    71: {
        "en": "Slight snowfall",
        "fr": "Faibles chutes de neige",
        "ar": "تساقط ثلوج خفيف"
    },
    73: {
        "en": "Moderate snowfall",
        "fr": "Chutes de neige modérées",
        "ar": "تساقط ثلوج متوسط"
    },
    75: {
        "en": "Heavy snowfall",
        "fr": "Fortes chutes de neige",
        "ar": "تساقط ثلوج كثيف"
    },
    80: {
        "en": "Slight rain showers",
        "fr": "Averses légères",
        "ar": "زخات مطر خفيفة"
    },
    81: {
        "en": "Moderate rain showers",
        "fr": "Averses modérées",
        "ar": "زخات مطر متوسطة"
    },
    82: {
        "en": "Violent rain showers",
        "fr": "Fortes averses",
        "ar": "زخات مطر قوية"
    },
    95: {
        "en": "Thunderstorm",
        "fr": "Orage",
        "ar": "عاصفة رعدية"
    },
    96: {
        "en": "Thunderstorm with slight hail",
        "fr": "Orage avec grêle légère",
        "ar": "عاصفة رعدية مع برد خفيف"
    },
    99: {
        "en": "Thunderstorm with heavy hail",
        "fr": "Orage avec forte grêle",
        "ar": "عاصفة رعدية مع برد كثيف"
    }
}


def get_weather_description(code, language="en"):
    weather = WEATHER_CODES.get(code)

    if weather is None:
        return {
            "en": "Unknown weather conditions",
            "fr": "Conditions météorologiques inconnues",
            "ar": "أحوال الطقس غير معروفة"
        }.get(language, "Unknown weather conditions")

    return weather.get(language, weather["en"])


def get_coordinates(location):
    """
    Search for a city using the Open-Meteo geocoding API.
    """

    params = {
        "name": location,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    url = GEOCODING_URL + "?" + urllib.parse.urlencode(params)

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "TravelChatbot/1.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))

        results = data.get("results", [])

        if not results:
            return None

        city = results[0]

        return {
            "name": city.get("name", location),
            "country": city.get("country", ""),
            "latitude": city["latitude"],
            "longitude": city["longitude"],
            "timezone": city.get("timezone", "auto")
        }

    except Exception as error:
        raise Exception(f"Geocoding API error: {error}")


def get_weather_data(location):
    """
    Retrieve current weather and a 3-day forecast.
    """

    city = get_coordinates(location)

    if city is None:
        return None

    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "is_day,"
            "precipitation,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "daily": (
            "weather_code,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_probability_max"
        ),
        "forecast_days": 3,
        "timezone": "auto"
    }

    url = FORECAST_URL + "?" + urllib.parse.urlencode(params)

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "TravelChatbot/1.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))

        current = data.get("current", {})
        daily = data.get("daily", {})

        forecast = []

        dates = daily.get("time", [])

        for i in range(len(dates)):
            forecast.append({
                "date": dates[i],
                "weather_code": daily["weather_code"][i],
                "temperature_max": daily["temperature_2m_max"][i],
                "temperature_min": daily["temperature_2m_min"][i],
                "precipitation_probability": (
                    daily["precipitation_probability_max"][i]
                )
            })

        return {
            "city": city["name"],
            "country": city["country"],
            "timezone": city["timezone"],
            "current": {
                "temperature": current.get("temperature_2m"),
                "feels_like": current.get("apparent_temperature"),
                "humidity": current.get("relative_humidity_2m"),
                "wind_speed": current.get("wind_speed_10m"),
                "precipitation": current.get("precipitation"),
                "weather_code": current.get("weather_code")
            },
            "forecast": forecast
        }

    except Exception as error:
        raise Exception(f"Weather API error: {error}")


if __name__ == "__main__":

    location = "Tunis"

    print(f"\nWeather test for {location}")
    print("=" * 45)

    try:
        result = get_weather_data(location)

        if result:
            print("City:", result["city"], result["country"])
            print("Temperature:", result["current"]["temperature"], "°C")
            print(
                "Conditions:",
                get_weather_description(
                    result["current"]["weather_code"]
                )
            )

            print("\n3-day forecast:")

            for day in result["forecast"]:
                print(
                    day["date"],
                    "| Min:", day["temperature_min"], "°C",
                    "| Max:", day["temperature_max"], "°C"
                )
        else:
            print("City not found.")

    except Exception as error:
        print("Error:", error)
