"""Natijadagi "siz kabi odamlar" bloki.

Ikki manba bor:
1. Xarakterim'ning o'z statistikasi — yakunlangan natijalar soni OWN_STATS_MIN_TOTAL
   dan oshgach ishlatiladi. Bu O'zbekiston foydalanuvchilari bo'yicha haqiqiy raqam.
2. Undan oldin — dunyoda keng keltiriladigan taxminiy ulush (MBTI qo'llanmasi,
   AQSh namunasi, 1998). Shuning uchun matnda "taxminan" va "dunyo tadqiqotlari"
   deyiladi: bu O'zbekiston raqami emas.
"""

from __future__ import annotations

# Foizda. Manba: Myers, McCaulley, Quenk, Hammer — MBTI Manual (3rd ed., 1998), AQSh namunasi.
WORLD_SHARE: dict[str, float] = {
    "ISTJ": 11.6, "ISFJ": 13.8, "INFJ": 1.5, "INTJ": 2.1,
    "ISTP": 5.4, "ISFP": 8.8, "INFP": 4.4, "INTP": 3.3,
    "ESTP": 4.3, "ESFP": 8.5, "ENFP": 8.1, "ENTP": 3.2,
    "ESTJ": 8.7, "ESFJ": 12.3, "ENFJ": 2.5, "ENTJ": 1.8,
}

# Shuncha yakunlangan natija yig'ilmaguncha o'z statistikamizni ko'rsatmaymiz:
# kichik sonda ulush tasodifiy bo'ladi ("10 kishidan 3 tasi" — ishonchsiz).
OWN_STATS_MIN_TOTAL = 300

RARE_BELOW = 4.0
COMMON_FROM = 8.0


def _per_hundred(share: float) -> int:
    return max(1, int(share + 0.5))


def _label(share: float) -> str:
    if share < RARE_BELOW:
        return "Siz kamyob tiplardan birisiz."
    if share >= COMMON_FROM:
        return "Siz eng ko‘p uchraydigan tiplardan birisiz."
    return "Sizning tipingiz o‘rtacha uchraydi."


def _comfort(share: float) -> str:
    if share < RARE_BELOW:
        return "Atrofingizda siz kabilar kam, shuning uchun ba’zan sizni tushunishmaydi. Bu xato emas, farq."
    if share >= COMMON_FROM:
        return "Atrofingizda siz kabi odamlar ko‘p, ular bilan tez til topishasiz."
    return "Siz kabi odamlar har bir jamoada bir-ikkita topiladi."


def build_type_rarity(
    result_type: str | None,
    *,
    name: str,
    language: str,
    type_count: int = 0,
    total: int = 0,
) -> dict | None:
    """Blok uchun matnlar. O'zbekchadan boshqa tilda yoki noma'lum tipda None."""
    if language != "uz" or not result_type or result_type not in WORLD_SHARE:
        return None
    world = WORLD_SHARE[result_type]
    if total >= OWN_STATS_MIN_TOTAL and type_count > 0:
        share = type_count * 100 / total
        return {
            "source": "own",
            "label": _label(share),
            "line": f"Xarakterim’dan o‘tgan {total} kishidan {type_count} tasi siz kabi «{name}».",
            "comfort": _comfort(share),
        }
    return {
        "source": "world",
        "label": _label(world),
        "line": f"Dunyo tadqiqotlariga ko‘ra, taxminan har 100 kishidan {_per_hundred(world)} tasi «{name}».",
        "comfort": _comfort(world),
    }
