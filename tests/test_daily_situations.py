"""Kunlik vaziyatlar: bugungi to'plam, obuna, javob, statistika, seriya va xabarlar."""

from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select

from app.bot import daily_flow, messages
from app.bot.test_flow import _FinishedView, result_keyboard
from app.config import settings
from app.models.enums import NotificationStatus
from app.models.notification import NotificationOutbox
from app.personality.daily_situations_uz import SITUATIONS
from app.personality.share_code import share_code_for_session
from app.services import daily_situation_service as daily
from app.services.premium_payment_service import PremiumPaymentService, format_price_uzs
from tests.helpers import complete_session, db_session, session_by_token

CHAT = 777001
DAY = date(2027, 1, 5)


def _subscribed(client, chat_id: int = CHAT, *, option_index: int = 0):
    token = complete_session(client, option_index=option_index)
    with db_session(client) as db:
        session = session_by_token(db, token)
        assert daily.subscribe(db, chat_id=chat_id, session=session) == daily.SUBSCRIBED
        db.commit()
        return session.result_type, share_code_for_session(db, session)


def test_every_situation_has_four_options_two_per_pole_and_proper_apostrophes():
    assert len(SITUATIONS) >= 45
    assert len({item.id for item in SITUATIONS}) == len(SITUATIONS)
    for item in SITUATIONS:
        poles = sorted(pole for _text, pole in item.options)
        first, second = item.dimension.lower()
        assert poles == sorted([first, first, second, second]), item.id
        texts = [item.text, item.tip, *(text for text, _pole in item.options)]
        assert all("'" not in text for text in texts), item.id


def test_same_three_situations_for_everyone_with_different_dimensions():
    today = daily.situations_for(DAY)
    assert len(today) == daily.PER_DAY
    assert len({item.dimension for item in today}) == daily.PER_DAY
    assert daily.situations_for(DAY) == today
    assert daily.situations_for(DAY + timedelta(days=1)) != today


def test_subscribe_requires_a_finished_test(client):
    with db_session(client) as db:
        assert daily.subscribe(db, chat_id=CHAT, session=None) == daily.NOT_READY


def test_answer_shows_stats_type_match_and_next_situation(client):
    result_type, _code = _subscribed(client)
    first = daily.situations_for(DAY)[0]
    with db_session(client) as db:
        view = daily_flow.answer_view(db, CHAT, f"{daily_flow.ANSWER_PREFIX}{first.id}:0", today=DAY)
        db.commit()
    assert view.alert is None
    assert "Bugun 1 kishi javob berdi" in view.text
    assert "A — 100% ← siz" in view.text
    assert first.tip in view.text
    assert "Bugungi vaziyat 2/3" in view.following.text

    pole = first.options[0][1]
    index = {"EI": 0, "SN": 1, "TF": 2, "JP": 3}[first.dimension]
    expected = "xarakteringizga mos" if result_type[index].lower() == pole else "boshqacha tanlaydi"
    assert expected in view.text


def test_second_tap_does_not_change_the_answer(client):
    _subscribed(client)
    first = daily.situations_for(DAY)[0]
    with db_session(client) as db:
        daily_flow.answer_view(db, CHAT, f"{daily_flow.ANSWER_PREFIX}{first.id}:0", today=DAY)
        again = daily_flow.answer_view(db, CHAT, f"{daily_flow.ANSWER_PREFIX}{first.id}:2", today=DAY)
        db.commit()
    assert "Sizning javobingiz: A)" in again.text
    assert again.following is None


def test_old_situation_is_rejected(client):
    _subscribed(client)
    yesterday = daily.situations_for(DAY - timedelta(days=1))[0]
    with db_session(client) as db:
        view = daily_flow.answer_view(db, CHAT, f"{daily_flow.ANSWER_PREFIX}{yesterday.id}:0", today=DAY)
    assert view.alert == daily_flow.STALE_TEXT


def test_finishing_the_day_shows_streak_and_a_task(client):
    _subscribed(client)
    with db_session(client) as db:
        for offset in (2, 1, 0):
            day = DAY - timedelta(days=offset)
            for item in daily.situations_for(day):
                daily.record_answer(db, chat_id=CHAT, situation_id=item.id, option_index=1, day=day)
        db.commit()
        view = daily_flow.next_view(db, CHAT, DAY)
    assert "Bugungi vaziyatlar tugadi" in view.text
    assert "Seriya: 3 kun" in view.text
    assert "Bugungi kichik vazifa" in view.text
    assert view.keyboard is None


def test_streak_counts_from_yesterday_until_today_is_answered(client):
    _subscribed(client)
    with db_session(client) as db:
        for offset in (3, 1):
            day = DAY - timedelta(days=offset)
            item = daily.situations_for(day)[0]
            daily.record_answer(db, chat_id=CHAT, situation_id=item.id, option_index=0, day=day)
        db.commit()
        assert daily.streak(db, CHAT, DAY) == 1


def test_same_type_majority_needs_at_least_three_answers(client):
    result_type, _code = _subscribed(client)
    first = daily.situations_for(DAY)[0]
    with db_session(client) as db:
        for chat_id in (1, 2, 3):
            db.add(
                daily.DailyAnswer(
                    chat_id=chat_id, day=DAY, situation_id=first.id, option_index=3, result_type=result_type
                )
            )
        db.commit()
        view = daily_flow.answer_view(db, CHAT, f"{daily_flow.ANSWER_PREFIX}{first.id}:0", today=DAY)
    assert "Bugun 4 kishi javob berdi" in view.text
    assert "larning ko‘pchiligi: D" in view.text


def test_morning_queue_once_per_day_and_stop_cancels_it(client):
    _subscribed(client)
    with db_session(client) as db:
        assert daily.enqueue_morning(db, DAY) == 1
        daily.enqueue_morning(db, DAY)
        db.commit()
        rows = db.scalars(select(NotificationOutbox).where(NotificationOutbox.chat_id == CHAT)).all()
        assert len(rows) == 1 and rows[0].params == {"day": DAY.isoformat()}

        assert daily.unsubscribe(db, CHAT) is True
        db.commit()
        db.refresh(rows[0])
        assert rows[0].status == NotificationStatus.CANCELLED.value
        assert daily.enqueue_morning(db, DAY + timedelta(days=1)) == 0


def test_morning_message_is_skipped_when_stale_or_unsubscribed(client, monkeypatch):
    _subscribed(client)
    monkeypatch.setattr(daily, "local_today", lambda now=None: DAY)
    with db_session(client) as db:
        message = daily_flow.morning_message(db, CHAT, DAY.isoformat())
        assert isinstance(message, messages.Message)
        assert "Xayrli tong" in message.text
        stale = daily_flow.morning_message(db, CHAT, (DAY - timedelta(days=1)).isoformat())
        assert stale.status == NotificationStatus.CANCELLED.value
        daily.unsubscribe(db, CHAT)
        off = daily_flow.morning_message(db, CHAT, DAY.isoformat())
        assert off.status == NotificationStatus.CANCELLED.value


def test_join_by_share_code_sends_welcome_and_first_situation(client):
    token = complete_session(client)
    with db_session(client) as db:
        code = share_code_for_session(db, session_by_token(db, token))
        db.commit()
        text, following = daily_flow.join_view(db, 555, share_code=code)
        db.commit()
        assert "har kuni soat 9:00 da 3 ta hayotiy vaziyat" in text
        assert "Bugungi vaziyat 1/3" in following.text
        assert daily.get_subscriber(db, 555).enabled is True


def test_join_without_test_asks_to_take_it(client):
    with db_session(client) as db:
        text, following = daily_flow.join_view(db, 556, share_code=None)
    assert text == daily_flow.NOT_READY_TEXT and following is None


def test_scheduler_window_uses_tashkent_time():
    morning = datetime(2027, 1, 5, 4, 30, tzinfo=timezone.utc)  # 09:30 Toshkent
    assert daily.local_today(morning) == date(2027, 1, 5)
    assert morning.astimezone(daily.TASHKENT_TZ).hour >= daily.SEND_HOUR


def test_bot_result_offers_daily_situations():
    view = _FinishedView(
        token="t", result_type="ISTP", title="x", short_description="y",
        result_url="https://e.uz/r", share_url="https://e.uz/s", share_code="abc123",
    )
    buttons = [button for row in result_keyboard(view).inline_keyboard for button in row]
    assert any(button.callback_data == "dv:join:abc123" for button in buttons)


def test_result_page_links_to_daily_situations_in_telegram(client, monkeypatch):
    monkeypatch.setattr(settings, "bot_username", "XarakterimBot")
    token = complete_session(client)
    page = client.get(f"/personality/result/{token}").text
    assert "Har kuni 3 ta hayotiy vaziyat" in page
    assert "https://t.me/XarakterimBot?start=daily_" in page


# --------------------------- bot handlerlari ---------------------------


def _fake_message():
    from unittest.mock import AsyncMock, MagicMock

    from aiogram.types import Message

    message = MagicMock(spec=Message)
    message.answer = AsyncMock()
    message.edit_text = AsyncMock()
    return message


def test_handlers_join_answer_and_stop(client, monkeypatch):
    import asyncio
    from types import SimpleNamespace
    from unittest.mock import AsyncMock

    from aiogram.filters import CommandObject

    from app.bot import handlers

    monkeypatch.setattr("app.bot.handlers.SessionLocal", client.testing_session_factory)
    token = complete_session(client)
    with db_session(client) as db:
        code = share_code_for_session(db, session_by_token(db, token))
        db.commit()

    message = _fake_message()
    message.from_user = SimpleNamespace(id=CHAT)
    command = CommandObject(prefix="/", command="start", args=f"daily_{code}")
    asyncio.run(handlers.cmd_start_deeplink(message, command, AsyncMock()))
    sent = [call.args[0] for call in message.answer.await_args_list]
    assert "3 ta hayotiy vaziyat" in sent[0] and "Bugungi vaziyat 1/3" in sent[1]

    first = daily.situations_for(daily.local_today())[0]
    query = AsyncMock()
    query.data = f"{daily_flow.ANSWER_PREFIX}{first.id}:1"
    query.from_user.id = CHAT
    query.message = _fake_message()
    asyncio.run(daily_flow.cb_answer(query))
    assert "Sizning javobingiz: B)" in query.message.edit_text.await_args.args[0]
    assert "Bugungi vaziyat 2/3" in query.message.answer.await_args.args[0]

    stop = _fake_message()
    stop.from_user = SimpleNamespace(id=CHAT)
    asyncio.run(daily_flow.cmd_stop(stop))
    assert stop.answer.await_args.args[0] == daily_flow.STOPPED_TEXT


def test_outbox_worker_builds_the_morning_message(client, monkeypatch):
    from app.bot.outbox_worker import build_message
    from app.services.notification_outbox import DAILY_SITUATION

    _subscribed(client)
    monkeypatch.setattr(daily, "local_today", lambda now=None: DAY)
    row = NotificationOutbox(kind=DAILY_SITUATION, chat_id=CHAT, params={"day": DAY.isoformat()}, schema_version=1)
    with db_session(client) as db:
        message = build_message(db, row)
    assert isinstance(message, messages.Message)
    assert message.keyboard.inline_keyboard[0][0].callback_data == daily_flow.GO_CALLBACK


# --------------------------- admin ko'rsatkichlari ---------------------------


def test_admin_stats_count_today_week_and_day7_return(client):
    from app.models.daily_situation import DailySubscriber

    with db_session(client) as db:
        joined = datetime(2026, 12, 20, 6, 0, tzinfo=timezone.utc)
        db.add_all(
            [
                DailySubscriber(chat_id=1, result_type="ISTP", created_at=joined),
                DailySubscriber(chat_id=2, result_type="ENFP", created_at=joined),
                DailySubscriber(chat_id=3, result_type="ISTJ", enabled=False, created_at=joined),
                DailySubscriber(chat_id=4, result_type="INFJ", created_at=datetime(2027, 1, 3, tzinfo=timezone.utc)),
            ]
        )
        for chat_id, day in ((1, date(2026, 12, 27)), (1, DAY), (2, date(2026, 12, 21)), (4, DAY)):
            item = daily.situations_for(day)[0]
            db.add(daily.DailyAnswer(chat_id=chat_id, day=day, situation_id=item.id, option_index=0))
        db.commit()
        stats = daily.admin_stats(db, DAY)
    assert (stats.active, stats.stopped) == (3, 1)
    assert stats.answered_today == 2
    assert stats.answered_7d == 2
    # 20-dekabrda obuna bo'lgan 3 kishidan faqat 1-chi 27-dekabr va undan keyin ham javob bergan.
    assert (stats.d7_returned, stats.d7_base, stats.d7_rate) == (1, 3, 33)
    assert stats.last_days[0] == (DAY, 2)


def test_admin_dashboard_shows_daily_block(client):
    from tests.helpers import admin_login

    admin_login(client)
    page = client.get("/admin").text
    assert "Kunlik vaziyatlar (qaytib kelish)" in page
    assert "7 kundan keyin ham qaytgan" in page


# --------------------------- seriya mukofotlari ---------------------------


def _answer_days(db, chat_id: int, days: int, *, option_index: int = 0, include_today: bool = True) -> None:
    last = 0 if include_today else 1
    for offset in range(days - 1 + last, last - 1, -1):
        day = DAY - timedelta(days=offset)
        for item in daily.situations_for(day):
            daily.record_answer(db, chat_id=chat_id, situation_id=item.id, option_index=option_index, day=day)


def _bind(db, token: str, chat_id: int) -> None:
    session = session_by_token(db, token)
    session.telegram_user_id = chat_id
    daily.subscribe(db, chat_id=chat_id, session=session)


def test_day_seven_gives_weekly_report_and_three_day_premium_once(client):
    from app.services.premium_access import has_premium_access

    token = complete_session(client)
    with db_session(client) as db:
        _bind(db, token, CHAT)
        _answer_days(db, CHAT, 6, include_today=False)
        today = daily.situations_for(DAY)
        for item in today[:2]:
            daily.record_answer(db, chat_id=CHAT, situation_id=item.id, option_index=0, day=DAY)
        db.commit()
        view = daily_flow.answer_view(db, CHAT, f"{daily_flow.ANSWER_PREFIX}{today[2].id}:0", today=DAY)
        db.commit()
        text = view.following.text
        assert "Seriya: 7 kun" in text
        assert "Haftalik hisobotingiz" in text and "Bu hafta 21 ta vaziyatga javob berdingiz" in text
        assert "3 kunga ochildi" in text and f"/personality/result/{token}" in text
        assert has_premium_access(session_by_token(db, token))

        again = daily_flow.next_view(db, CHAT, DAY)
        assert "Sovg‘a" not in again.text and "Haftalik" not in again.text
        assert daily.grant_streak_rewards(db, CHAT, 7) == daily.Reward()


def test_reward_link_is_not_sent_to_someone_who_joined_by_public_code(client):
    token = complete_session(client)
    with db_session(client) as db:
        session = session_by_token(db, token)
        daily.subscribe(db, chat_id=CHAT, session=session)  # telegram_user_id bog'lanmagan
        reward = daily.grant_streak_rewards(db, CHAT, 7)
    assert reward.trial_days == daily.TRIAL_DAYS and reward.session_token is None
    assert token not in "\n".join(daily_flow.reward_text(reward))


def test_day_fourteen_discount_lowers_the_premium_price(client, monkeypatch):
    from app.config import settings as app_settings

    monkeypatch.setattr(app_settings, "payment_card_number", "8600 0000 0000 0000")
    monkeypatch.setattr(app_settings, "bot_username", "XarakterimBot")
    token = complete_session(client)
    with db_session(client) as db:
        _bind(db, token, CHAT)
        assert daily.grant_streak_rewards(db, CHAT, 14).trial_days == daily.TRIAL_DAYS
        reward = daily.grant_streak_rewards(db, CHAT, 14)
        db.commit()
        assert reward.discount_percent == 30
        session_id = session_by_token(db, token).id
        price = daily.premium_price_for_session(db, session_id, 10000)
        assert price == 7000
        assert daily.premium_price_for_session(db, session_id, 10000, now=utc_later(8)) == 10000
        # Trial premium tugagach sahifada chegirmali narx ko'rinadi.
        session_by_token(db, token).premium_until = None
        db.commit()
        discounted = daily.premium_price_for_session(db, session_id, app_settings.premium_price)
    page = client.get(f"/personality/result/{token}").text
    assert "Seriya sovg‘asi: −30%" in page
    assert f"— {format_price_uzs(discounted)}" in page

    with db_session(client) as db:
        payment = PremiumPaymentService(db).begin_web_manual_payment(token)
        assert payment.amount == discounted


def utc_later(days: int) -> datetime:
    return datetime.now(timezone.utc) + timedelta(days=days)


def test_paid_user_gets_no_trial_or_discount(client):
    token = complete_session(client)
    with db_session(client) as db:
        _bind(db, token, CHAT)
        session_by_token(db, token).is_premium = True
        assert daily.grant_streak_rewards(db, CHAT, 14) == daily.Reward()


def test_weekly_report_counts_matches_and_surprise(client):
    result_type, _code = _subscribed(client)
    with db_session(client) as db:
        _answer_days(db, CHAT, 7, option_index=0)
        report = daily.weekly_report(db, CHAT, DAY, result_type)
    assert report.answers == 21
    assert 0 <= report.matched <= 21 and report.strongest_pole in daily_flow.POLE_PHRASES


def test_production_bot_start_link_subscribes_to_daily_situations(client, monkeypatch):
    """Ishlab chiqarishdagi bot `bot.main` orqali ishlaydi — /start daily_<kod> u yerda ham ishlashi kerak."""
    import asyncio
    from types import SimpleNamespace
    from unittest.mock import AsyncMock

    from aiogram.filters import CommandObject

    import bot.main
    from bot.handlers import start

    monkeypatch.setattr("app.bot.handlers.SessionLocal", client.testing_session_factory)
    monkeypatch.setattr("bot.handlers.start.SessionLocal", client.testing_session_factory)
    token = complete_session(client)
    with db_session(client) as db:
        code = share_code_for_session(db, session_by_token(db, token))
        db.commit()

    message = _fake_message()
    message.from_user = SimpleNamespace(
        id=CHAT, username="tester", first_name="Test", last_name=None, language_code="uz", is_bot=False
    )
    command = CommandObject(prefix="/", command="start", args=f"daily_{code}")
    asyncio.run(start.cmd_start_deeplink(message, command, AsyncMock()))
    sent = [call.args[0] for call in message.answer.await_args_list]
    assert any("3 ta hayotiy vaziyat" in text for text in sent)
    assert any("Bugungi vaziyat 1/3" in text for text in sent)
    assert daily_flow.router in bot.main.create_dispatcher().sub_routers
