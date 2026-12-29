"""Kunlik vaziyatlar — botdagi interfeys.

Oqim:
1. Har kuni 09:00 da (Toshkent) obunachilarga "Bugungi vaziyatlar tayyor" xabari
   navbatga qo'yiladi (`run_scheduler`), yetkazishni umumiy navbat ishchisi qiladi.
2. "Boshlash" bosilganda birinchi javob berilmagan vaziyat chiqadi.
3. Javobdan keyin xabar shu joyda statistika bilan almashtiriladi va keyingi vaziyat
   yuboriladi. Uchtasi tugagach — seriya va xarakterga mos kichik vazifa.

Mantiq `app/services/daily_situation_service.py` da; bu yerda faqat matn va tugmalar.
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from datetime import date

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from sqlalchemy.orm import Session, sessionmaker

from app.bot.messages import Message as OutboxMessage
from app.bot.messages import Outcome
from app.config import settings
from app.database import SessionLocal
from app.models.enums import NotificationStatus
from app.personality.daily_situations_uz import Situation
from app.personality.daily_tasks_uz import build_daily_tasks
from app.personality.type_profiles_uz import TYPE_PROFILES_UZ
from app.services import daily_situation_service as daily
from app.timeutils import TASHKENT_TZ, utcnow

logger = logging.getLogger(__name__)

router = Router()

GO_CALLBACK = "dv:go"
ANSWER_PREFIX = "dv:a:"
JOIN_PREFIX = "dv:join:"
DEEPLINK_PREFIX = "daily_"
LETTERS = ("A", "B", "C", "D", "E", "F")

POLE_PHRASES = {
    "e": "odamlar bilan bo‘lishib, birga harakat qilish",
    "i": "avval o‘zingizda o‘ylab olish",
    "s": "aniq faktga va tajribaga tayanish",
    "n": "imkoniyat va kelajakni ko‘rish",
    "t": "mantiq va adolatga tayanish",
    "f": "odamlarning ko‘nglini o‘ylash",
    "j": "reja va tartibga tayanish",
    "p": "vaziyatga qarab moslashish",
}
_DIMENSION_INDEX = {"EI": 0, "SN": 1, "TF": 2, "JP": 3}

NOT_READY_TEXT = (
    "Kunlik vaziyatlar xarakteringizga moslab beriladi, shuning uchun avval testdan o‘ting: /test"
)
STOPPED_TEXT = "Kunlik vaziyatlar to‘xtatildi. Qayta yoqish uchun: /bugun"
NOT_SUBSCRIBED_STOP_TEXT = "Siz kunlik vaziyatlarga obuna emassiz."
STALE_TEXT = "Bu vaziyatning vaqti o‘tdi. Bugungilari: /bugun"


def type_name(result_type: str | None) -> str:
    profile = TYPE_PROFILES_UZ.get((result_type or "").upper())
    return str(profile["name"]) if profile else ""


# --------------------------- matnlar ---------------------------


def question_text(number: int, situation: Situation) -> str:
    lines = [f"🎯 Bugungi vaziyat {number}/{daily.PER_DAY}", "", situation.text, ""]
    lines += [f"{LETTERS[index]}) {text}" for index, (text, _pole) in enumerate(situation.options)]
    return "\n".join(lines)


def question_keyboard(situation: Situation) -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton(text=LETTERS[index], callback_data=f"{ANSWER_PREFIX}{situation.id}:{index}")
        for index in range(len(situation.options))
    ]
    return InlineKeyboardMarkup(inline_keyboard=[buttons])


def insight_text(situation: Situation, option_index: int, result_type: str | None) -> str:
    pole = situation.options[option_index][1]
    line = f"Bu javob — {POLE_PHRASES[pole]}."
    name = type_name(result_type)
    if not name or not result_type:
        return line
    letter = result_type[_DIMENSION_INDEX[situation.dimension]].lower()
    if letter == pole:
        return f"{line} Bu sizning «{name}» xarakteringizga mos."
    return (
        f"{line} Qiziq: «{name}»lar odatda boshqacha tanlaydi — "
        "bu safar siz o‘zingizning boshqa tomoningizni ko‘rsatdingiz."
    )


def _percent(part: int, total: int) -> int:
    return round(part * 100 / total) if total else 0


def answered_text(
    number: int, situation: Situation, option_index: int, stats: daily.Stats, result_type: str | None
) -> str:
    chosen = situation.options[option_index][0]
    lines = [
        f"🎯 Bugungi vaziyat {number}/{daily.PER_DAY}",
        "",
        situation.text,
        "",
        f"✅ Sizning javobingiz: {LETTERS[option_index]}) {chosen}",
        insight_text(situation, option_index, result_type),
        "",
        f"📊 Bugun {stats.total} kishi javob berdi:",
    ]
    for index, count in enumerate(stats.counts):
        mark = " ← siz" if index == option_index else ""
        lines.append(f"{LETTERS[index]} — {_percent(count, stats.total)}%{mark}")
    name = type_name(result_type)
    # Bitta-ikkita javobdan "ko'pchilik" deyish noto'g'ri bo'lardi.
    if name and stats.same_type_total >= 3:
        top = max(range(len(stats.same_type_counts)), key=lambda index: stats.same_type_counts[index])
        lines.append(f"«{name}»larning ko‘pchiligi: {LETTERS[top]}")
    lines += ["", f"💡 {situation.tip}"]
    return "\n".join(lines)


def _result_link(token: str | None) -> str:
    if not token:
        return "Natija sahifangizni qayta oching — o‘zgarish o‘sha yerda ko‘rinadi."
    return f"{settings.public_base_url.rstrip('/')}/personality/result/{token}"


def reward_text(reward: daily.Reward) -> list[str]:
    if reward.trial_days:
        return [
            "",
            f"🎁 Sovg‘a! {daily.TRIAL_STREAK} kunlik seriyangiz uchun to‘liq natijangiz "
            f"(premium bo‘limlar) {reward.trial_days} kunga ochildi.",
            _result_link(reward.session_token),
        ]
    if reward.discount_percent and reward.discount_until:
        until = reward.discount_until.astimezone(TASHKENT_TZ).strftime("%d.%m")
        return [
            "",
            f"🎁 {daily.DISCOUNT_STREAK} kunlik seriya uchun sovg‘a: to‘liq natijaga "
            f"{reward.discount_percent}% chegirma, {until} gacha.",
            _result_link(reward.session_token),
        ]
    return []


def weekly_text(report: daily.WeeklyReport | None, result_type: str | None) -> list[str]:
    if report is None:
        return []
    lines = ["", "📈 Haftalik hisobotingiz", f"Bu hafta {report.answers} ta vaziyatga javob berdingiz."]
    name = type_name(result_type)
    if name:
        lines.append(
            f"{report.matched} tasida «{name}» xarakteriga mos tanladingiz ({report.matched_percent}%)."
        )
    if report.strongest_pole:
        lines.append(f"Eng ko‘p tayangan tomoningiz: {POLE_PHRASES[report.strongest_pole]}.")
    if report.surprise_pole:
        lines.append(
            f"Kutilmagan tomoningiz: {POLE_PHRASES[report.surprise_pole]} — {report.surprise_count} marta."
        )
    return lines


def finished_text(
    streak_days: int,
    result_type: str | None,
    *,
    reward: daily.Reward | None = None,
    report: daily.WeeklyReport | None = None,
) -> str:
    lines = ["✅ Bugungi vaziyatlar tugadi!", "", f"🔥 Seriya: {streak_days} kun ketma-ket"]
    if streak_days in daily.STREAK_MILESTONES:
        lines.append(f"Barakalla! {streak_days} kun ketma-ket o‘zingizni kuzatib boryapsiz.")
    lines += weekly_text(report, result_type)
    if reward is not None:
        lines += reward_text(reward)
    tasks = build_daily_tasks(result_type)
    if tasks:
        task = tasks[(max(streak_days, 1) - 1) % len(tasks)]
        lines += ["", f"👉 Bugungi kichik vazifa («{type_name(result_type)}» uchun):", task.task]
    lines += ["", "Ertaga soat 9:00 da yangi vaziyatlar keladi."]
    return "\n".join(lines)


def start_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🎯 Boshlash", callback_data=GO_CALLBACK)]]
    )


def morning_text(streak_days: int) -> str:
    lines = [
        "☀️ Xayrli tong! Bugungi 3 ta vaziyat tayyor.",
        "",
        "Hayotiy vaziyatda siz nima qilgan bo‘lardingiz? Javob bering va boshqalar nima tanlaganini ko‘ring.",
    ]
    if streak_days:
        lines += ["", f"🔥 Seriya: {streak_days} kun. Uzib qo‘ymang!"]
    return "\n".join(lines)


def welcome_text(result_type: str | None) -> str:
    name = type_name(result_type)
    who = f"siz kabi «{name}»lar" if name else "boshqalar"
    return (
        "☀️ Ajoyib! Endi har kuni soat 9:00 da 3 ta hayotiy vaziyat yuboraman.\n\n"
        f"Javob berasiz va {who} nima tanlaganini ko‘rasiz.\n\n"
        "Bugungilari: /bugun · To‘xtatish: /stop"
    )


# --------------------------- navbat xabari ---------------------------


def morning_message(db: Session, chat_id: int, day_iso: str) -> OutboxMessage | Outcome:
    """Navbat ishchisi uchun. Obuna o'chgan yoki kun o'tib ketgan bo'lsa — bekor."""
    subscriber = daily.get_subscriber(db, chat_id)
    if subscriber is None or not subscriber.enabled:
        return Outcome(status=NotificationStatus.CANCELLED.value, error="obuna o‘chirilgan")
    today = daily.local_today()
    if day_iso != today.isoformat():
        return Outcome(status=NotificationStatus.CANCELLED.value, error="kun o‘tib ketgan")
    if daily.next_unanswered(db, chat_id, today) is None:
        return Outcome(status=NotificationStatus.CANCELLED.value, error="bugun javob berib bo‘lgan")
    return OutboxMessage(text=morning_text(daily.streak(db, chat_id, today)), keyboard=start_keyboard())


# --------------------------- DB ishi (sinxron) ---------------------------


@dataclass(frozen=True)
class _Next:
    text: str
    keyboard: InlineKeyboardMarkup | None


def next_view(db: Session, chat_id: int, today: date | None = None, *, just_finished: bool = False) -> _Next:
    """Navbatdagi vaziyat yoki "bugun tugadi" xabari.

    `just_finished` — oxirgi javob hozirgina berildi: shu payt mukofot va haftalik
    hisobot qo'shiladi (/bugun qayta bosilganda takrorlanmaydi).
    """
    day = today or daily.local_today()
    subscriber = daily.get_subscriber(db, chat_id)
    result_type = subscriber.result_type if subscriber else None
    pending = daily.next_unanswered(db, chat_id, day)
    if pending is None:
        streak_days = daily.streak(db, chat_id, day)
        if not just_finished:
            return _Next(finished_text(streak_days, result_type), None)
        reward = daily.grant_streak_rewards(db, chat_id, streak_days)
        report = (
            daily.weekly_report(db, chat_id, day, result_type)
            if streak_days and streak_days % daily.REPORT_EVERY == 0
            else None
        )
        return _Next(finished_text(streak_days, result_type, reward=reward, report=report), None)
    number, situation = pending
    return _Next(question_text(number, situation), question_keyboard(situation))


@dataclass(frozen=True)
class _Answered:
    text: str | None
    following: _Next | None
    alert: str | None = None


def answer_view(db: Session, chat_id: int, data: str, today: date | None = None) -> _Answered:
    day = today or daily.local_today()
    try:
        situation_id, raw_index = data.removeprefix(ANSWER_PREFIX).split(":", 1)
        option_index = int(raw_index)
    except ValueError:
        return _Answered(None, None, alert=STALE_TEXT)
    outcome = daily.record_answer(
        db, chat_id=chat_id, situation_id=situation_id, option_index=option_index, day=day
    )
    if outcome is None:
        return _Answered(None, None, alert=STALE_TEXT)
    subscriber = daily.get_subscriber(db, chat_id)
    result_type = subscriber.result_type if subscriber else None
    stats = daily.situation_stats(db, day=day, situation=outcome.situation, result_type=result_type)
    text = answered_text(outcome.number, outcome.situation, outcome.option_index, stats, result_type)
    following = None if outcome.already else next_view(db, chat_id, day, just_finished=True)
    return _Answered(text, following)


def join_view(db: Session, chat_id: int, *, share_code: str | None) -> tuple[str, _Next | None]:
    """Obuna: deeplink kodi bo'yicha yoki shu Telegram foydalanuvchisining oxirgi natijasi bo'yicha."""
    session = daily.session_by_share_code(db, share_code) if share_code else None
    if session is None:
        session = daily.latest_completed_session(db, chat_id)
    if session is None:
        existing = daily.get_subscriber(db, chat_id)
        if existing is not None and existing.result_type:
            existing.enabled = True
            return welcome_text(existing.result_type), next_view(db, chat_id)
        return NOT_READY_TEXT, None
    status = daily.subscribe(db, chat_id=chat_id, session=session)
    if status == daily.NOT_READY:
        return NOT_READY_TEXT, None
    following = next_view(db, chat_id)
    if status == daily.ALREADY:
        return "Siz allaqachon obunasiz. Bugungi vaziyatlar:", following
    return welcome_text(session.result_type), following


def today_view(db: Session, chat_id: int) -> tuple[str | None, _Next | None]:
    """/bugun: obuna bo'lmagan, lekin testdan o'tgan odam shu yerda obuna bo'ladi."""
    subscriber = daily.get_subscriber(db, chat_id)
    if subscriber is None or not subscriber.enabled:
        return join_view(db, chat_id, share_code=None)
    return None, next_view(db, chat_id)


# --------------------------- handlerlar ---------------------------


async def _send_next(message: Message, view: _Next) -> None:
    from app.bot.handlers import _safe_telegram

    await _safe_telegram("answer", message.answer(view.text, reply_markup=view.keyboard))


async def send_join(message: Message, chat_id: int, share_code: str | None) -> None:
    from app.bot.handlers import _run_db_commit, _safe_telegram

    text, following = await _run_db_commit(lambda db: join_view(db, chat_id, share_code=share_code))
    await _safe_telegram("answer", message.answer(text))
    if following is not None:
        await _send_next(message, following)


@router.message(Command("bugun"))
async def cmd_today(message: Message) -> None:
    from app.bot.handlers import _run_db_commit, _safe_telegram

    user = message.from_user
    if not user:
        return
    intro, following = await _run_db_commit(lambda db: today_view(db, user.id))
    if intro:
        await _safe_telegram("answer", message.answer(intro))
    if following is not None:
        await _send_next(message, following)


@router.message(Command("stop"))
async def cmd_stop(message: Message) -> None:
    from app.bot.handlers import _run_db_commit, _safe_telegram

    user = message.from_user
    if not user:
        return
    stopped = await _run_db_commit(lambda db: daily.unsubscribe(db, user.id))
    await _safe_telegram("answer", message.answer(STOPPED_TEXT if stopped else NOT_SUBSCRIBED_STOP_TEXT))


@router.callback_query(F.data == GO_CALLBACK)
async def cb_go(query: CallbackQuery) -> None:
    from app.bot.handlers import _run_db, _safe_telegram

    await _safe_telegram("callback_answer", query.answer())
    if not isinstance(query.message, Message):
        return
    user_id = query.from_user.id
    view = await _run_db(lambda db: next_view(db, user_id))
    await _send_next(query.message, view)


@router.callback_query(F.data.startswith(JOIN_PREFIX))
async def cb_join(query: CallbackQuery) -> None:
    from app.bot.handlers import _safe_telegram

    await _safe_telegram("callback_answer", query.answer())
    if not isinstance(query.message, Message):
        return
    code = (query.data or "").removeprefix(JOIN_PREFIX) or None
    await send_join(query.message, query.from_user.id, code)


@router.callback_query(F.data.startswith(ANSWER_PREFIX))
async def cb_answer(query: CallbackQuery) -> None:
    from app.bot.handlers import _run_db_commit, _safe_telegram

    user_id = query.from_user.id
    data = query.data or ""
    result = await _run_db_commit(lambda db: answer_view(db, user_id, data))
    if result.alert:
        await _safe_telegram("callback_answer", query.answer(result.alert, show_alert=True))
        return
    await _safe_telegram("callback_answer", query.answer())
    if not isinstance(query.message, Message) or result.text is None:
        return
    await _safe_telegram("edit_text", query.message.edit_text(result.text, reply_markup=None))
    if result.following is not None:
        await _send_next(query.message, result.following)


# --------------------------- rejalashtiruvchi ---------------------------


def _enqueue_today(factory: sessionmaker, day: date) -> int:
    db = factory()
    try:
        count = daily.enqueue_morning(db, day)
        db.commit()
        return count
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


async def run_scheduler(factory: sessionmaker = SessionLocal, *, interval: float = 60.0) -> None:
    """Har daqiqada tekshiradi; kuniga bir marta (09:00–21:00 oralig'ida) navbatga qo'yadi.

    Jarayon qayta ishga tushsa ham takror yuborilmaydi: navbat kaliti kun bo'yicha noyob.
    """
    done_for: date | None = None
    while True:
        try:
            local = utcnow().astimezone(TASHKENT_TZ)
            if daily.SEND_HOUR <= local.hour < daily.LAST_SEND_HOUR and done_for != local.date():
                count = await asyncio.to_thread(_enqueue_today, factory, local.date())
                done_for = local.date()
                logger.info("Kunlik vaziyatlar navbatga qo‘yildi: %s ta obunachi", count)
        except Exception:
            logger.exception("Kunlik vaziyatlarni rejalashtirib bo‘lmadi")
        await asyncio.sleep(interval)
