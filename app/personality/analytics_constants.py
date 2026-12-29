"""Test analytics: intent va feedback qiymatlari hamda admin ko'rinishi."""

from __future__ import annotations

# Eski qiymatlar (strengths, self_understanding) saqlangan sessiyalar uchun qoladi.
INTENT_VALUES: frozenset[str] = frozenset(
    {"strengths", "career", "self_understanding", "curiosity", "family", "money", "stress"}
)

# Test boshida ko‘rsatiladigan variantlar: "Hozir sizni nima ko‘proq o‘ylantiryapti?"
INTENT_OPTIONS: tuple[tuple[str, str], ...] = (
    ("career", "intent.option.career"),
    ("family", "intent.option.family"),
    ("money", "intent.option.money"),
    ("stress", "intent.option.stress"),
    ("curiosity", "intent.option.curiosity"),
)

FEEDBACK_RATING_VALUES: frozenset[str] = frozenset({"very_accurate", "partly_accurate", "not_accurate"})

FEEDBACK_INTEREST_VALUES: frozenset[str] = frozenset(
    {"career", "strengths", "relationships", "stress", "confidence"}
)

DEFAULT_SOURCE = "direct"
# PyCharm / localhost DEV_MODE: analitikada telegram-webapp bilan aralashmasin.
DEV_BROWSER_SOURCE = "dev-browser"

INTENT_ADMIN_LABELS: dict[str, str] = {
    "strengths": "Kuchli tomonlar",
    "career": "Kasb/yo‘nalish",
    "self_understanding": "O‘zini tushunish",
    "curiosity": "Shunchaki qiziqish",
    "family": "Oila va yaqinlar",
    "money": "Pul",
    "stress": "Charchoq va stress",
}

FEEDBACK_RATING_ADMIN_LABELS: dict[str, str] = {
    "very_accurate": "Juda mos",
    "partly_accurate": "Qisman mos",
    "not_accurate": "Unchalik mos emas",
}

FEEDBACK_INTEREST_ADMIN_LABELS: dict[str, str] = {
    "career": "Kasb va ish yo‘nalishi",
    "strengths": "Kuchli va zaif tomonlar",
    "relationships": "Munosabatlar",
    "stress": "Stress paytida",
    "confidence": "O‘ziga ishonch",
}


def intent_admin_label(code: str | None) -> str:
    if not code:
        return "—"
    return INTENT_ADMIN_LABELS.get(code, code)


def feedback_rating_admin_label(code: str | None) -> str:
    if not code:
        return "—"
    return FEEDBACK_RATING_ADMIN_LABELS.get(code, code)


def feedback_interest_admin_label(code: str | None) -> str:
    if not code:
        return "—"
    return FEEDBACK_INTEREST_ADMIN_LABELS.get(code, code)
