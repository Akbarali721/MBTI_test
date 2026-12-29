"""Har kunga bitta kichik vazifa (kunlik vaziyatlardan keyin ko'rsatiladi).

Har kuni bitta mavzu va bitta aniq ish. Matnlar yangi yozilmaydi: tip profili
(`TYPE_PROFILES_UZ`) va har bir xususiyatning foydasi/zarari (`LIFE`) dan olinadi —
natija sahifasida ko'rgan gapi bilan botdagi gap bir-biriga zid bo'lmaydi.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.personality.result_life import LIFE
from app.personality.type_profiles_uz import TYPE_PROFILES_UZ

TOTAL_DAYS = 7


@dataclass(frozen=True)
class DailyTask:
    day: int
    title: str
    why: str
    task: str


def _lower_first(text: str) -> str:
    return text[:1].lower() + text[1:] if text else text


def _life(letter: str) -> tuple[str, str]:
    _good, harm, action = LIFE["uz"][letter]
    return harm, action


def build_daily_tasks(result_type: str | None) -> list[DailyTask] | None:
    """7 ta vazifa yoki noma'lum tip uchun None."""
    profile = TYPE_PROFILES_UZ.get((result_type or "").upper())
    if not profile:
        return None
    code = result_type.upper()  # type: ignore[union-attr]
    ei, sn, tf, jp = (letter.lower() for letter in code)
    strength_title, strength_text = profile["strengths"][0]  # type: ignore[index]

    tasks = [
        (
            "Kuchli tomoningizdan boshlaymiz",
            f"{strength_title}: {_lower_first(str(strength_text))}",
            profile["today"],
        ),
        ("Gapirish va ichda saqlash", *_life(ei)),
        ("Yaqinlaringiz bilan", *_life(tf)),
        ("Pul", profile["money"], profile["money_tip"]),
        ("Yangi imkoniyatlar", *_life(sn)),
        ("Reja va vaqt", *_life(jp)),
        (
            "Charchoq va dam olish",
            f"Sizni ko‘proq charchatadigan narsalar: {_lower_first(str(profile['drains']))}",
            f"Bugun o‘zingizni tiklash uchun shulardan biriga kamida bir soat ajrating: "
            f"{_lower_first(str(profile['recharge']))}",
        ),
    ]
    return [
        DailyTask(day=index, title=title, why=str(why), task=str(task))
        for index, (title, why, task) in enumerate(tasks, start=1)
    ]
