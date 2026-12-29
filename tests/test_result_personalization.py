"""Preference-based free result copy follows stored scores, not the type essay."""

from app.personality.result_life import LIFE
from app.personality.result_personalization import build_result_profile
from app.repositories.personality_repository import PersonalityRepository
from app.seed.personality_placeholders import DIMENSION_POLES
from tests.helpers import complete_session, db_session, session_by_token


def _favor_left(question):
    left, _right = DIMENSION_POLES[question.dimension]
    return 0 if question.primary_pole == left else 3


def _favor_right(question):
    _left, right = DIMENSION_POLES[question.dimension]
    return 0 if question.primary_pole == right else 3


def _profile(**scores):
    base = {"e": 4, "i": 18, "s": 18, "n": 4, "t": 18, "f": 4, "j": 18, "p": 4}
    base.update(scores)
    return build_result_profile(**base, language="uz")


def test_strong_introversion_and_extraversion_read_differently():
    inward = _profile(e=4, i=18)
    outward = _profile(e=18, i=4)
    assert "o‘zingiz o‘ylab" in inward["summary"][0]
    assert "gaplashib" in outward["summary"][0]
    assert inward["show_type_heading"] is True
    assert "uyatchan" not in " ".join(inward["summary"]).lower()


def test_close_scores_are_not_a_firm_conclusion():
    profile = _profile(s=9, n=7, j=8, p=6)
    text = " ".join(profile["summary"])
    assert profile["notes"][1]["ambiguous"] is True
    assert profile["notes"][3]["ambiguous"] is True
    assert "ko‘proq aniq narsalarga qaraysiz, lekin" in text
    assert "ko‘proq reja bilan ishlaysiz, lekin" in text
    assert profile["show_type_heading"] is False


def test_complete_ties_do_not_name_a_winner_or_a_type_heading():
    profile = build_result_profile(
        e=9, i=9, s=9, n=9, t=9, f=9, j=9, p=9, language="uz"
    )
    text = " ".join(profile["summary"])
    assert profile["show_type_heading"] is False
    # Teng ball ham natija beradi: har yo‘nalishga gap, kuchli tomon va maslahat bor.
    assert len(profile["summary"]) == 4
    assert len(profile["strengths"]) == 3
    assert len(profile["challenges"]) == 2
    assert profile["today"] and "ko‘proq" not in text


def test_result_never_says_it_could_not_tell():
    for scores in ({"e": 2, "i": 4, "s": 5, "n": 3, "t": 3, "f": 3, "j": 2, "p": 3}, dict.fromkeys("eisntfjp", 9)):
        for language in ("uz", "ru"):
            profile = build_result_profile(**scores, language=language)
            assert profile["portrait"] and len(profile["summary"]) == 4
            assert all(note["example"] for note in profile["notes"])
            assert profile["strengths"] and profile["challenges"] and profile["tips"]
            assert "ko‘rinmadi" not in str(profile) and "ajralib chiqmadi" not in str(profile)


def test_same_letters_with_different_gaps_do_not_share_one_essay():
    firm = _profile()
    close = build_result_profile(
        e=9, i=7, s=9, n=7, t=9, f=7, j=9, p=7, language="uz"
    )
    assert firm["summary"] != close["summary"]
    assert firm["show_type_heading"] is True
    assert close["show_type_heading"] is False


def test_intent_frames_today_without_inventing_a_goal():
    plain = build_result_profile(
        e=4, i=18, s=18, n=4, t=18, f=4, j=18, p=4, language="uz", intent=None
    )
    career = build_result_profile(
        e=4, i=18, s=18, n=4, t=18, f=4, j=18, p=4, language="uz", intent="career"
    )
    unknown = build_result_profile(
        e=4, i=18, s=18, n=4, t=18, f=4, j=18, p=4, language="uz", intent="startup"
    )
    assert career["today"].startswith("Ish yoki o‘qishdagi")
    assert plain["today"] == unknown["today"]
    assert "startap" not in career["today"].lower()


def test_russian_profile_does_not_fall_back_to_uzbek_sentences():
    profile = build_result_profile(
        e=18, i=4, s=18, n=4, t=18, f=4, j=18, p=4, language="ru"
    )
    text = " ".join(profile["summary"])
    assert "По вашим ответам" in text
    assert "Javoblaringizga" not in text
    assert "Холодно" not in text


def test_clear_and_tied_pages_keep_free_access_and_the_premium_lock(client):
    tied = complete_session(client)
    tied_page = client.get(f"/personality/result/{tied}")
    assert tied_page.status_code == 200
    assert "Javoblaringiz aralash chiqdi" in tied_page.text
    assert "mbti-premium-locked-note" in tied_page.text

    client.cookies.clear()
    clear = complete_session(client, option_picker=_favor_left)
    with db_session(client) as db:
        title = session_by_token(db, clear).result_type
        heading = PersonalityRepository(db).get_result_content(title, "uz").title
    clear_page = client.get(f"/personality/result/{clear}")
    assert heading in clear_page.text
    assert "Javoblaringiz aralash chiqdi" not in clear_page.text
    assert "mbti-premium-locked-note" in clear_page.text

    client.cookies.clear()
    other = complete_session(client, option_picker=_favor_right)
    with db_session(client) as db:
        other_heading = PersonalityRepository(db).get_result_content(
            session_by_token(db, other).result_type, "uz"
        ).title
    other_page = client.get(f"/personality/result/{other}")
    assert other_page.status_code == 200
    assert other_heading in other_page.text
    assert other_heading != heading
    assert "mbti-premium-locked-note" in other_page.text


def test_free_page_shows_benefit_harm_and_action_without_charts(client):
    token = complete_session(client)
    page = client.get(f"/personality/result/{token}").text
    article = page[page.index("mbti-flow-title") : page.index("mbti-disclaimer")]
    assert article.count("Foydasi") == article.count("Zarari") == article.count("Nima qilish kerak") == 4
    assert "<rect" not in article and "%" not in article
    for heading in ("Bu xuddi siz", "Kuchli tomonlaringiz", "Sizga mos kasblar", "vertsiz"):
        assert heading in article
    # Pullik bo‘limlar bepul sahifada faqat nomi bilan ko‘rinadi.
    assert "Pul bilan munosabatingiz" in page and "Maslahat:" not in page


def test_every_type_has_a_full_story():
    from app.personality.type_profiles_uz import TYPE_PROFILES_UZ
    from app.personality.type_story import build_type_story

    assert len(TYPE_PROFILES_UZ) == 16
    for code in TYPE_PROFILES_UZ:
        story = build_type_story(code, scores={"e": 3, "i": 9}, language="uz")
        assert story["name"] and len(story["signs"]) == 5 and len(story["careers"]) == 6
        assert story["ei_line"].startswith("Siz introvertsiz")
        assert all(story[key] for key in ("money", "relations", "drains", "recharge", "as_leader", "today"))
    assert build_type_story("ISTP", scores={"e": 5, "i": 5}, language="uz")["ei_line"].startswith("Siz ambivertsiz")
    assert build_type_story("ISTP", scores={"e": 5, "i": 5}, language="ru") is None


def test_chosen_topic_opens_for_free_with_a_matching_action():
    from app.personality.type_story import build_type_story

    scores = {"e": 3, "i": 9, "s": 9, "n": 3, "t": 9, "f": 3, "j": 3, "p": 9}
    money = build_type_story("ISTP", scores=scores, language="uz", intent="money")
    assert money["focus"]["title"] == "Pul"
    assert money["today"] == money["focus"]["action"] and "7 kunda" in money["today"]
    assert "Pul bilan munosabatingiz" not in money["locked"]
    career = build_type_story("ISTP", scores=scores, language="uz", intent="career")
    assert len(career["free_careers"]) == 6 and career["more_careers"] == []
    family = build_type_story("ISTP", scores=scores, language="uz", intent="family")
    assert "tinglang" in family["focus"]["action"]
    assert build_type_story("ISTP", scores=scores, language="uz", intent="curiosity")["focus"] is None


def test_family_topic_appears_on_the_free_result_page(client):
    from tests.helpers import complete_session

    token = complete_session(client, intent="family")
    page = client.get(f"/personality/result/{token}").text
    assert "Siz tanlagan mavzu" in page and "Oila va yaqinlar" in page and "Bugun qiling" in page
    assert "Maslahat:" not in page


def test_every_reading_has_benefit_harm_and_action():
    keys = {"e", "i", "s", "n", "t", "f", "j", "p", "ei", "sn", "tf", "jp"}
    for language in ("uz", "ru"):
        assert set(LIFE[language]) == keys
        assert all(len(parts) == 3 and all(parts) for parts in LIFE[language].values())
