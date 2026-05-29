from difflib import SequenceMatcher
import re


def normalize_text(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"https?://\S+", "", value)
    value = re.sub(r"[^\w\sа-яё]", " ", value, flags=re.IGNORECASE)
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def calculate_title_similarity(left: str, right: str) -> float:
    return SequenceMatcher(None, normalize_text(left), normalize_text(right)).ratio()
