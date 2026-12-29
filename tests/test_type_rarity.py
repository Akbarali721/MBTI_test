from app.personality.type_profiles_uz import TYPE_PROFILES_UZ
from app.personality.type_rarity import OWN_STATS_MIN_TOTAL, WORLD_SHARE, build_type_rarity


def test_world_shares_cover_all_types_and_sum_to_about_100():
    assert set(WORLD_SHARE) == set(TYPE_PROFILES_UZ)
    assert 99 <= sum(WORLD_SHARE.values()) <= 101


def test_world_figure_is_shown_until_enough_own_results():
    rarity = build_type_rarity("ESTP", name="Harakatchan", language="uz", type_count=10, total=50)
    assert rarity["source"] == "world"
    assert "har 100 kishidan 4 tasi «Harakatchan»" in rarity["line"]
    assert rarity["label"] == "Sizning tipingiz o‘rtacha uchraydi."


def test_rare_and_common_labels():
    assert "kamyob" in build_type_rarity("INFJ", name="Maslahatchi", language="uz")["label"]
    assert "ko‘p uchraydigan" in build_type_rarity("ISFJ", name="Ishonchli tayanch", language="uz")["label"]


def test_own_statistics_replace_world_figure_after_threshold():
    rarity = build_type_rarity(
        "ESTP", name="Harakatchan", language="uz", type_count=52, total=OWN_STATS_MIN_TOTAL + 940
    )
    assert rarity["source"] == "own"
    assert rarity["line"] == "Xarakterim’dan o‘tgan 1240 kishidan 52 tasi siz kabi «Harakatchan»."


def test_no_block_for_other_languages_or_unknown_type():
    assert build_type_rarity("ESTP", name="x", language="ru") is None
    assert build_type_rarity(None, name="x", language="uz") is None


def test_rarity_block_and_invite_on_result_page(client):
    from tests.helpers import complete_session

    token = complete_session(client)
    page = client.get(f"/personality/result/{token}").text
    assert "Siz kabi odamlar" in page
    assert "har 100 kishidan" in page and "Raqam taxminiy" in page
    assert 'data-copy-target="rarity-invite-text"' in page
    assert "/personality" in page.split('id="rarity-invite-text"', 1)[1].split("</span>", 1)[0]
