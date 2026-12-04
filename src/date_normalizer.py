
import re
from datetime import datetime, date
from zoneinfo import ZoneInfo

import dateparser


TIMEZONE = "Africa/Tunis"


def normalize_arabizi_date(text):
    """Convertit les expressions temporelles Arabizi en anglais."""

    normalized = text.lower().strip()

    replacements = [
        (r"\bba3d\s+ghodwa\b", "day after tomorrow"),
        (r"\bghodwa\b", "tomorrow"),
        (r"\bel\s+youm\b", "today"),
        (r"\blyoum\b", "today"),
        (r"\b3am\s+jey\b", "next year"),
    ]

    for pattern, replacement in replacements:
        normalized = re.sub(
            pattern,
            replacement,
            normalized,
            flags=re.IGNORECASE
        )

    return normalized


def normalize_arabic_date(text):
    """Convertit les expressions temporelles arabes en anglais."""

    normalized = text.strip()

    replacements = [
        ("بعد غد", "day after tomorrow"),
        ("بعد غداً", "day after tomorrow"),
        ("غدًا", "tomorrow"),
        ("غداً", "tomorrow"),
        ("غدا", "tomorrow"),
        ("اليوم", "today"),
        ("أمس", "yesterday"),
        ("البارحة", "yesterday"),
    ]

    for original, replacement in replacements:
        normalized = normalized.replace(original, replacement)

    return normalized


def normalize_date(date_text, language="en", reference_date=None):
    """
    Convertit une expression de date en format YYYY-MM-DD.

    reference_date peut être :
    - None : date actuelle à Tunis
    - un objet date
    - une chaîne au format YYYY-MM-DD
    """

    if not date_text or not isinstance(date_text, str):
        return None

    if reference_date is None:
        reference_date = datetime.now(
            ZoneInfo(TIMEZONE)
        ).date()

    elif isinstance(reference_date, str):
        try:
            reference_date = date.fromisoformat(reference_date)
        except ValueError:
            return None

    elif isinstance(reference_date, datetime):
        reference_date = reference_date.date()

    if not isinstance(reference_date, date):
        return None

    reference_datetime = datetime(
        reference_date.year,
        reference_date.month,
        reference_date.day,
        12,
        0,
        tzinfo=ZoneInfo(TIMEZONE)
    )

    text = date_text.strip()

    if language == "arabizi":
        text = normalize_arabizi_date(text)
        languages = ["en", "fr"]

    elif language == "ar":
        text = normalize_arabic_date(text)
        languages = ["en", "fr"]

    elif language == "fr":
        languages = ["fr", "en"]

    else:
        languages = ["en", "fr"]

    try:
        parsed_date = dateparser.parse(
            text,
            languages=languages,
            settings={
                "RELATIVE_BASE": reference_datetime,
                "TIMEZONE": TIMEZONE,
                "RETURN_AS_TIMEZONE_AWARE": True,
                "PREFER_DATES_FROM": "future",
                "DATE_ORDER": "DMY",
                "STRICT_PARSING": False
            }
        )
    except (ValueError, TypeError):
        return None

    if parsed_date is None:
        return None

    return parsed_date.date().isoformat()


if __name__ == "__main__":

    reference = "2026-12-01"

    examples = [
        ("tomorrow", "en"),
        ("demain", "fr"),
        ("غدا", "ar"),
        ("غدًا", "ar"),
        ("بعد غد", "ar"),
        ("ba3d ghodwa", "arabizi"),
        ("ghodwa", "arabizi"),
        ("lyoum", "arabizi"),
        ("25 December", "en"),
        ("15 décembre", "fr"),
        ("25/12/2026", "fr"),
        ("28/12/2026", "fr"),
    ]

    for expression, language in examples:
        result = normalize_date(
            expression,
            language,
            reference
        )

        print(f"{expression} ({language}) => {result}")
