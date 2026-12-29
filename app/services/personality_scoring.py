"""Scoring and type resolution for E/I, S/N, T/F, J/P dimensions.

Tie-break (when dimension totals are equal after weighted scoring):
1. Compare sum of +3 ("strong") contributions per pole from answered items.
2. If still tied, compare sum of +1 ("weak") contributions per pole.
3. If still tied, the answer to the dimension's anchor question decides
   (`tie_letters`, see `anchor_tie_letters`). Same answers always give the same type.
4. Only when no anchor answer exists (old sessions), a SHA-256 bit of `tie_salt` picks
   a stored letter. That letter is only a stable key. Equal totals stay low-confidence so the UI
   can describe the dimension as ambiguous.
"""

import hashlib
from dataclasses import dataclass

from app.personality.constants import DIMENSION_LOW_CONFIDENCE_MAX_GAP

STRONG_OPTION_WEIGHT = 3
WEAK_OPTION_WEIGHT = 1


@dataclass(frozen=True)
class DimensionPairPercent:
    left_label: str
    left_percent: int
    right_label: str
    right_percent: int
    low_confidence: bool = False


@dataclass(frozen=True)
class PersonalityScores:
    e: int
    i: int
    s: int
    n: int
    t: int
    f: int
    j: int
    p: int


@dataclass(frozen=True)
class PersonalityResult:
    result_type: str
    scores: PersonalityScores
    ei: DimensionPairPercent
    sn: DimensionPairPercent
    tf: DimensionPairPercent
    jp: DimensionPairPercent


def _pair_percent(
    left_score: int,
    right_score: int,
    left_label: str,
    right_label: str,
    *,
    low_confidence: bool,
) -> DimensionPairPercent:
    total = left_score + right_score
    if total == 0:
        return DimensionPairPercent(left_label, 50, right_label, 50, low_confidence=low_confidence)
    left_percent = round(left_score / total * 100)
    right_percent = 100 - left_percent
    return DimensionPairPercent(
        left_label, left_percent, right_label, right_percent, low_confidence=low_confidence
    )


def _is_low_confidence(left_score: int, right_score: int) -> bool:
    return abs(left_score - right_score) <= DIMENSION_LOW_CONFIDENCE_MAX_GAP


def _stable_tie_letter(tie_salt: str, left_letter: str, right_letter: str) -> str:
    """Same salt and letters always return the same side, including across processes."""
    payload = f"{tie_salt}\0{left_letter}\0{right_letter}".encode()
    if hashlib.sha256(payload).digest()[0] % 2 == 0:
        return left_letter
    return right_letter


def _resolve_letter(
    left_score: int,
    right_score: int,
    left_letter: str,
    right_letter: str,
    *,
    strong_left: int,
    strong_right: int,
    weak_left: int,
    weak_right: int,
    tie_salt: str,
    tie_letter: str | None = None,
) -> tuple[str, bool]:
    low_confidence = _is_low_confidence(left_score, right_score)
    if left_score > right_score:
        return left_letter, low_confidence
    if right_score > left_score:
        return right_letter, low_confidence

    low_confidence = True
    if strong_left > strong_right:
        return left_letter, low_confidence
    if strong_right > strong_left:
        return right_letter, low_confidence
    if weak_left > weak_right:
        return left_letter, low_confidence
    if weak_right > weak_left:
        return right_letter, low_confidence
    if tie_letter in (left_letter, right_letter):
        return tie_letter, low_confidence
    # Stored letter only. Callers must treat low_confidence as an ambiguous dimension.
    if _stable_tie_letter(tie_salt, left_letter, right_letter) == left_letter:
        return left_letter, low_confidence
    return right_letter, low_confidence


def calculate_personality_result(
    e: int,
    i: int,
    s: int,
    n: int,
    t: int,
    f: int,
    j: int,
    p: int,
    *,
    strong_e: int = 0,
    strong_i: int = 0,
    strong_s: int = 0,
    strong_n: int = 0,
    strong_t: int = 0,
    strong_f: int = 0,
    strong_j: int = 0,
    strong_p: int = 0,
    weak_e: int = 0,
    weak_i: int = 0,
    weak_s: int = 0,
    weak_n: int = 0,
    weak_t: int = 0,
    weak_f: int = 0,
    weak_j: int = 0,
    weak_p: int = 0,
    tie_salt: str = "",
    tie_letters: dict[str, str] | None = None,
) -> PersonalityResult:
    tie_letters = tie_letters or {}
    scores = PersonalityScores(e=e, i=i, s=s, n=n, t=t, f=f, j=j, p=p)

    e_letter, ei_low = _resolve_letter(
        e,
        i,
        "E",
        "I",
        strong_left=strong_e,
        strong_right=strong_i,
        weak_left=weak_e,
        weak_right=weak_i,
        tie_salt=f"{tie_salt}:ei",
        tie_letter=tie_letters.get("ei"),
    )
    s_letter, sn_low = _resolve_letter(
        s,
        n,
        "S",
        "N",
        strong_left=strong_s,
        strong_right=strong_n,
        weak_left=weak_s,
        weak_right=weak_n,
        tie_salt=f"{tie_salt}:sn",
        tie_letter=tie_letters.get("sn"),
    )
    t_letter, tf_low = _resolve_letter(
        t,
        f,
        "T",
        "F",
        strong_left=strong_t,
        strong_right=strong_f,
        weak_left=weak_t,
        weak_right=weak_f,
        tie_salt=f"{tie_salt}:tf",
        tie_letter=tie_letters.get("tf"),
    )
    j_letter, jp_low = _resolve_letter(
        j,
        p,
        "J",
        "P",
        strong_left=strong_j,
        strong_right=strong_p,
        weak_left=weak_j,
        weak_right=weak_p,
        tie_salt=f"{tie_salt}:jp",
        tie_letter=tie_letters.get("jp"),
    )

    result_type = e_letter + s_letter + t_letter + j_letter
    return PersonalityResult(
        result_type=result_type,
        scores=scores,
        ei=_pair_percent(i, e, "Introvert (I)", "Ekstravert (E)", low_confidence=ei_low),
        sn=_pair_percent(s, n, "Sensor (S)", "Intuitiv (N)", low_confidence=sn_low),
        tf=_pair_percent(t, f, "Mantiqiy (T)", "Hisliy (F)", low_confidence=tf_low),
        jp=_pair_percent(j, p, "Rejalovchi (J)", "Improvisatsiya (P)", low_confidence=jp_low),
    )


# Har yo‘nalish uchun hal qiluvchi savollar: V3 dagi har yo‘nalishning birinchi savoli.
def _anchor_texts() -> dict[str, str]:
    from app.seed.personality_questions_uz_v3 import PERSONALITY_QUESTIONS_UZ_V3

    firsts: dict[str, str] = {}
    for text, dimension, _options in PERSONALITY_QUESTIONS_UZ_V3:
        firsts.setdefault(dimension.value.lower(), text)
    return {text: dim for dim, text in firsts.items()}


_POLES = {"ei": ("e", "i"), "sn": ("s", "n"), "tf": ("t", "f"), "jp": ("j", "p")}


def anchor_tie_letters(answers: list[tuple[str, dict[str, int]]]) -> dict[str, str]:
    """Hal qiluvchi savolga berilgan javobdan har yo‘nalish uchun harf.

    `answers`: (savol matni, variantning ballari {"e": 3, "i": 0, ...}).
    Javob qaysi qutbga ball bersa, o‘sha harf qaytadi.
    """
    anchors = _anchor_texts()
    letters: dict[str, str] = {}
    for text, scores in answers:
        dim = anchors.get(text)
        if dim is None:
            continue
        left, right = _POLES[dim]
        if scores.get(left, 0) > scores.get(right, 0):
            letters[dim] = left.upper()
        elif scores.get(right, 0) > scores.get(left, 0):
            letters[dim] = right.upper()
    return letters


def personality_result_from_stored(
    result_type: str,
    e: int,
    i: int,
    s: int,
    n: int,
    t: int,
    f: int,
    j: int,
    p: int,
    *,
    ei_low_confidence: bool,
    sn_low_confidence: bool,
    tf_low_confidence: bool,
    jp_low_confidence: bool,
) -> PersonalityResult:
    """Build display scores from persisted values. Do not re-resolve letters.

    Completion already chose `result_type` with strong/weak votes and `tie_salt`.
    Re-running `calculate_personality_result` without those inputs can flip a tied
    letter. Percent bars and low-confidence flags come from what was stored.
    """
    return PersonalityResult(
        result_type=result_type,
        scores=PersonalityScores(e=e, i=i, s=s, n=n, t=t, f=f, j=j, p=p),
        ei=_pair_percent(
            i, e, "Introvert (I)", "Ekstravert (E)", low_confidence=ei_low_confidence
        ),
        sn=_pair_percent(
            s, n, "Sensor (S)", "Intuitiv (N)", low_confidence=sn_low_confidence
        ),
        tf=_pair_percent(
            t, f, "Mantiqiy (T)", "Hisliy (F)", low_confidence=tf_low_confidence
        ),
        jp=_pair_percent(
            j, p, "Rejalovchi (J)", "Improvisatsiya (P)", low_confidence=jp_low_confidence
        ),
    )
