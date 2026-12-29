"""V3 — sodda tildagi savollar: tuzilma, V2 dan mustaqillik va to'liq o'tish."""

from collections import Counter

from sqlalchemy import select

from app.config import settings
from app.models.personality import PersonalityQuestion
from app.personality.constants import QUESTION_BANK_V2, QUESTION_BANK_V3
from app.seed.personality_placeholders import question_bank_is_valid, seed_personality_questions
from app.seed.personality_questions_uz import PERSONALITY_QUESTIONS_UZ
from app.seed.personality_questions_uz_v3 import PERSONALITY_QUESTIONS_UZ_V3
from tests.helpers import complete_session, db_session, session_by_token

MAX_STEM_WORDS = 14
MAX_OPTION_WORDS = 9


def _texts(db, variant):
    return {
        row.id: row.text
        for row in db.scalars(select(PersonalityQuestion).where(PersonalityQuestion.variant == variant))
    }


def test_v3_shape_and_short_plain_text():
    assert len({text for text, _dim, _opts in PERSONALITY_QUESTIONS_UZ_V3}) == 24
    assert set(Counter(dim for _text, dim, _opts in PERSONALITY_QUESTIONS_UZ_V3).values()) == {6}
    for text, _dim, options in PERSONALITY_QUESTIONS_UZ_V3:
        assert len(set(options)) == 4
        assert len(text.split()) <= MAX_STEM_WORDS, text
        for item in (text, *options):
            assert "'" not in item and "`" not in item, item
        for option in options:
            assert len(option.split()) <= MAX_OPTION_WORDS, option


def test_v3_seed_keeps_v2_and_a_new_session_finishes(client, monkeypatch):
    with db_session(client) as db:
        before = _texts(db, QUESTION_BANK_V2)
        assert seed_personality_questions(db, force=True, variant=QUESTION_BANK_V3) == 48
        assert question_bank_is_valid(db, QUESTION_BANK_V3)
        assert _texts(db, QUESTION_BANK_V2) == before
        assert set(before.values()) == {row[0] for row in PERSONALITY_QUESTIONS_UZ}
        assert set(_texts(db, QUESTION_BANK_V3).values()) == {row[0] for row in PERSONALITY_QUESTIONS_UZ_V3}

    monkeypatch.setattr(settings, "question_variants", QUESTION_BANK_V3)
    token = complete_session(client)
    with db_session(client) as db:
        session = session_by_token(db, token)
        assert session.variant == QUESTION_BANK_V3
        assert session.result_type and len(session.result_type) == 4
    assert client.get(f"/personality/result/{token}").status_code == 200


# E/I da to‘liq teng javoblar: hal qiluvchi (birinchi) savolga yumshoq "I" javobi.
_EI_TIE_PLAN = (-1, 1, -3, 3, -1, 1)
_POLES = {"EI": ("e", "i"), "SN": ("s", "n"), "TF": ("t", "f"), "JP": ("j", "p")}


def _tie_picker(question):
    dim = question.dimension.value
    left, right = _POLES[dim]
    same_dim = [text for text, d, _ in PERSONALITY_QUESTIONS_UZ_V3 if d.value == dim]
    want = _EI_TIE_PLAN[same_dim.index(question.text)] if dim == "EI" else 3
    options = sorted(question.options, key=lambda option: option.id)
    for index, option in enumerate(options):
        if getattr(option, f"{left}_score") - getattr(option, f"{right}_score") == want:
            return index
    raise AssertionError(question.text)


def answer_v3_session(client):
    return complete_session(client, option_picker=_tie_picker)
