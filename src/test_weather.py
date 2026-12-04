
from src.weather_api import (
    get_coordinates,
    get_weather_data,
    get_weather_description
)

from src.weather_handler import process_weather


def test_city_coordinates():

    cities = ["Tunis", "Sousse", "Paris"]

    passed = 0

    print("\nTEST 1: CITY GEOCODING")
    print("=" * 50)

    for city in cities:

        result = get_coordinates(city)

        if result:
            print(f"[PASS] {city}: {result['latitude']}, {result['longitude']}")
            passed += 1
        else:
            print(f"[FAIL] {city}")

    print(f"\nGeocoding tests: {passed}/{len(cities)} passed")


def test_weather_api():

    print("\nTEST 2: WEATHER API")
    print("=" * 50)

    result = get_weather_data("Tunis")

    if result:
        print("[PASS] Weather data retrieved")

        print("City:", result["city"])
        print("Temperature:", result["current"]["temperature"])
        print("Humidity:", result["current"]["humidity"])
        print("Wind speed:", result["current"]["wind_speed"])

        print("\nForecast:")

        for day in result["forecast"]:
            print(
                day["date"],
                "| Min:", day["temperature_min"],
                "| Max:", day["temperature_max"]
            )

        assert len(result["forecast"]) == 3
        print("[PASS] 3-day forecast retrieved")

    else:
        print("[FAIL] Weather data not found")


def test_weather_description():

    print("\nTEST 3: WEATHER DESCRIPTIONS")
    print("=" * 50)

    assert get_weather_description(0, "en") == "Clear sky"
    assert get_weather_description(0, "fr") == "Ciel dégagé"

    print("[PASS] Weather descriptions")


def test_missing_location():

    print("\nTEST 4: MISSING LOCATION")
    print("=" * 50)

    result = process_weather(
        "What is the weather?",
        language="en"
    )

    print("Location:", result["location"])
    print("Answer:", result["answer"])

    assert result["location"] is None

    print("[PASS] Missing location handled correctly")


if __name__ == "__main__":

    test_city_coordinates()
    test_weather_api()
    test_weather_description()
    test_missing_location()
