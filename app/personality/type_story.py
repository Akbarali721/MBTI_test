"""Tipga bog‘langan jonli natija: kim ekansiz, kasblar, pul, oila, ish.

Test boshida odam "Hozir sizni nima ko‘proq o‘ylantiryapti?" savoliga javob beradi
(career, family, money, stress yoki curiosity). Natijada shu mavzu bo‘yicha alohida
bo‘lim BEPUL ochiladi: odam aynan o‘z savoliga javob va bugun qiladigan bitta ish oladi.
"""

from app.personality.constants import DIMENSION_LOW_CONFIDENCE_MAX_GAP
from app.personality.type_profiles_uz import TYPE_PROFILES_UZ

_EI_UZ = {
    "e": "Siz ekstravertsiz: odamlar orasida kuchga to‘lasiz, uzoq yolg‘izlik sizni zeriktiradi.",
    "e_close": (
        "Siz ko‘proq ekstravertsiz: odamlar bilan bo‘lishni yoqtirasiz, lekin ba’zan yolg‘iz qolgingiz ham "
        "keladi."
    ),
    "tie": "Siz ambivertsiz: davrada ham, yolg‘iz ham o‘zingizni yaxshi his qilasiz.",
    "i_close": (
        "Siz ko‘proq introvertsiz: odamlar bilan yaxshi chiqishasiz, lekin kuchni yolg‘iz qolganda "
        "yig‘asiz."
    ),
    "i": "Siz introvertsiz: kuchni yolg‘iz qolganda yig‘asiz, uzoq davra sizni charchatadi.",
}

FREE_CAREERS = 2

# Har mavzu uchun: sarlavha, qaysi yo‘nalishga qarab amal tanlanadi va uch xil amal
# (birinchi qutb, ikkinchi qutb, teng).
_FOCUS_ACTIONS = {
    "career": (
        "ei",
        {
            "e": (
                "Bugun o‘zingizni qiziqtirgan sohadagi bitta tajribali odamga yozing va 15 daqiqalik "
                "suhbat so‘rang."
            ),
            "i": (
                "Bugun o‘zingizga yoqadigan 3 ta ish turini yozing va har birining yoniga nega yoqishini "
                "yozing."
            ),
            "tie": (
                "Bugun qiziqqan sohangiz haqida bitta video ko‘ring, keyin o‘sha sohadagi bitta odamdan "
                "fikr so‘rang."
            ),
        },
    ),
    "family": (
        "tf",
        {
            "t": (
                "Bugun yaqiningiz gapirganda maslahat bermasdan oxirigacha tinglang va «seni tushunaman» "
                "deng."
            ),
            "f": (
                "Bugun sizni bezovta qilgan bitta narsani yaqiningizga xotirjam ayting, ichingizda "
                "saqlamang."
            ),
            "tie": "Bugun yaqiningizdan so‘rang: «senga hozir maslahat kerakmi yoki shunchaki tinglashimmi?»",
        },
    ),
    "money": (
        "jp",
        {
            "j": "Bu oy o‘zingizga dam olish uchun ham ozgina pul ajrating va uni alohida yozib qo‘ying.",
            "p": (
                "Bugun oxirgi 7 kunda pulingiz nimalarga ketganini yozib chiqing. Faqat yozing, o‘zingizni "
                "ayblamang."
            ),
            "tie": (
                "Bugun bitta qoida qo‘ying: ma’lum summadan qimmat narsani olishdan oldin bir kun o‘ylab "
                "ko‘raman."
            ),
        },
    ),
    "stress": (
        "ei",
        {
            "e": (
                "Bugun charchoqni bitta yaqin do‘stingiz bilan gaplashib chiqaring. Katta davra emas, "
                "bitta odam."
            ),
            "i": "Bugun o‘zingizga 30 daqiqa yolg‘izlik ajrating: telefonsiz, hech kimsiz.",
            "tie": (
                "Bugun o‘zingizdan so‘rang: «hozir menga suhbat kerakmi yoki tinchlik?» Va shunga qarab "
                "qiling."
            ),
        },
    ),
}

_FOCUS_TITLES = {
    "career": "Ish va kasb",
    "family": "Oila va yaqinlar",
    "money": "Pul",
    "stress": "Charchoq va stress",
}

_POLES = {"ei": ("e", "i"), "sn": ("s", "n"), "tf": ("t", "f"), "jp": ("j", "p")}


def _side(scores: dict[str, int], pair: str) -> str:
    left, right = _POLES[pair]
    if scores.get(left, 0) > scores.get(right, 0):
        return left
    if scores.get(right, 0) > scores.get(left, 0):
        return right
    return "tie"


def _ei_line(e: int, i: int) -> str:
    if e == i:
        return _EI_UZ["tie"]
    side = "e" if e > i else "i"
    return _EI_UZ[side if abs(e - i) > DIMENSION_LOW_CONFIDENCE_MAX_GAP else f"{side}_close"]


def _focus(
    intent: str | None, profile: dict[str, object], scores: dict[str, int]
) -> dict[str, object] | None:
    if intent not in _FOCUS_ACTIONS:
        return None
    pair, actions = _FOCUS_ACTIONS[intent]
    action = actions[_side(scores, pair)]
    if intent == "career":
        lines = [
            ("Sizga mos ish sharoiti", profile["as_employee"]),
            ("Sizga og‘ir keladi", profile["hard_work"]),
        ]
    elif intent == "family":
        lines = [
            ("Yaqinlaringiz bilan qandaysiz", profile["relations"]),
            ("Kim bilan oson", profile["easy_with"]),
            ("Kim bilan qiyinroq", profile["hard_with"]),
        ]
    elif intent == "money":
        lines = [
            ("Pulga munosabatingiz", profile["money"]),
            ("Maslahat", profile["money_tip"]),
        ]
    else:
        lines = [
            ("Sizni nima charchatadi", profile["drains"]),
            ("Nima tiklaydi", profile["recharge"]),
        ]
    return {"key": intent, "title": _FOCUS_TITLES[intent], "lines": lines, "action": action}


def build_type_story(
    result_type: str | None,
    *,
    scores: dict[str, int],
    language: str,
    intent: str | None = None,
) -> dict[str, object] | None:
    """O‘zbekcha jonli natija. Boshqa til yoki noma’lum tip uchun None (eski sahifa qoladi)."""
    if language != "uz" or not result_type:
        return None
    profile = TYPE_PROFILES_UZ.get(result_type.upper())
    if profile is None:
        return None
    careers = list(profile["careers"])
    focus = _focus(intent, profile, scores)
    focus_key = focus["key"] if focus else None
    # Odam tanlagan mavzu bepul ochiladi; qolganlari to‘liq natijada.
    locked = []
    if focus_key != "career":
        locked.append(f"Yana {len(careers) - FREE_CAREERS} ta mos kasb va sizga og‘ir keladigan ish")
    if focus_key != "money":
        locked.append("Pul bilan munosabatingiz")
    if focus_key != "family":
        locked.append("Oila va munosabatlar: kim bilan oson, kim bilan qiyin")
    if focus_key != "stress":
        locked.append("Sizni nima charchatadi va qanday tiklanasiz")
    locked += ["Ishda: rahbar va xodim sifatida", "Shaxsiy maslahatlar va PDF"]
    return {
        **profile,
        "type": result_type.upper(),
        "ei_line": _ei_line(scores.get("e", 0), scores.get("i", 0)),
        "focus": focus,
        "free_careers": careers if focus_key == "career" else careers[:FREE_CAREERS],
        "more_careers": [] if focus_key == "career" else careers[FREE_CAREERS:],
        "today": focus["action"] if focus else profile["today"],
        "locked": tuple(locked),
    }
