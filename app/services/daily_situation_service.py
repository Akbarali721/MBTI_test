"""Kunlik vaziyatlar: obuna, bugungi to'plam, javob, statistika va seriya.

Bu modul Telegramni bilmaydi (veb jarayonidan ham ishlatsa bo'ladi). Matnlarni
`app/bot/daily_flow.py` yig'adi.

Asosiy qoidalar:
* "Bugun" — Toshkent sanasi. Hamma bir kunda bir xil vaziyatlarni oladi, shuning
  uchun "bugun N kishi javob berdi" statistikasi ma'noga ega.
* Vaziyatlar ro'yxati tugasa, boshidan aylanadi (`EPOCH` dan beri o'tgan kunlar).
* Bitta vaziyatga bir marta javob beriladi — qayta bosish statistikani buzmaydi.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.daily_situation import DailyAnswer, DailySubscriber
from app.models.enums import NotificationStatus, PersonalitySessionStatus
from app.models.notification import NotificationOutbox
from app.models.personality import PersonalityTestSession
from app.personality.daily_situations_uz import SITUATIONS, Situation
from app.services.notification_outbox import DAILY_SITUATION, enqueue
from app.timeutils import TASHKENT_TZ, as_utc, utcnow

PER_DAY = 3
SEND_HOUR = 9
# Bot butun kun o'chib qolgan bo'lsa, kechqurun "Xayrli tong" yuborilmaydi.
LAST_SEND_HOUR = 21
EPOCH = date(2026, 1, 1)
# Shu kunlarga yetganda tabrik qo'shiladi.
STREAK_MILESTONES: frozenset[int] = frozenset({3, 7, 14, 30, 60, 100})

SUBSCRIBED = "subscribed"
ALREADY = "already"
NOT_READY = "not_ready"


def local_today(now: datetime | None = None) -> date:
    return (now or utcnow()).astimezone(TASHKENT_TZ).date()


def situations_for(day: date) -> list[Situation]:
    """Shu kunning vaziyatlari — hamma uchun bir xil."""
    blocks = max(1, len(SITUATIONS) // PER_DAY)
    start = ((day - EPOCH).days % blocks) * PER_DAY
    return list(SITUATIONS[start : start + PER_DAY])


def find_situation(situation_id: str) -> Situation | None:
    return next((item for item in SITUATIONS if item.id == situation_id), None)


# --- Obuna ---


def get_subscriber(db: Session, chat_id: int) -> DailySubscriber | None:
    return db.get(DailySubscriber, chat_id)


def latest_completed_session(db: Session, telegram_user_id: int) -> PersonalityTestSession | None:
    return db.scalar(
        select(PersonalityTestSession)
        .where(
            PersonalityTestSession.telegram_user_id == telegram_user_id,
            PersonalityTestSession.status == PersonalitySessionStatus.COMPLETED,
            PersonalityTestSession.result_type.is_not(None),
        )
        .order_by(PersonalityTestSession.id.desc())
        .limit(1)
    )


def session_by_share_code(db: Session, share_code: str) -> PersonalityTestSession | None:
    if not share_code or len(share_code) > 32:
        return None
    return db.scalar(select(PersonalityTestSession).where(PersonalityTestSession.share_code == share_code))


def subscribe(db: Session, *, chat_id: int, session: PersonalityTestSession | None) -> str:
    """Obuna qiladi yoki yangilaydi. Natijasiz sessiya bilan obuna qilinmaydi."""
    if session is None or session.status != PersonalitySessionStatus.COMPLETED or not session.result_type:
        return NOT_READY
    row = get_subscriber(db, chat_id)
    if row is None:
        db.add(DailySubscriber(chat_id=chat_id, session_id=session.id, result_type=session.result_type))
        db.flush()
        return SUBSCRIBED
    was_enabled = row.enabled
    row.session_id = session.id
    row.result_type = session.result_type
    row.enabled = True
    db.flush()
    return ALREADY if was_enabled else SUBSCRIBED


def unsubscribe(db: Session, chat_id: int) -> bool:
    row = get_subscriber(db, chat_id)
    if row is None or not row.enabled:
        return False
    row.enabled = False
    db.execute(
        update(NotificationOutbox)
        .where(
            NotificationOutbox.kind == DAILY_SITUATION,
            NotificationOutbox.chat_id == chat_id,
            NotificationOutbox.status == NotificationStatus.PENDING.value,
        )
        .values(status=NotificationStatus.CANCELLED.value, finished_at=utcnow())
    )
    db.flush()
    return True


def enqueue_morning(db: Session, day: date) -> int:
    """Barcha faol obunachilarga bugungi xabarni navbatga qo'yadi (takroran chaqirsa ham bir marta)."""
    chat_ids = db.scalars(select(DailySubscriber.chat_id).where(DailySubscriber.enabled.is_(True))).all()
    for chat_id in chat_ids:
        enqueue(
            db,
            kind=DAILY_SITUATION,
            chat_id=chat_id,
            params={"day": day.isoformat()},
            key=f"{DAILY_SITUATION}:{chat_id}:{day.isoformat()}",
        )
    return len(chat_ids)


# --- Javoblar ---


def answered_ids(db: Session, chat_id: int, day: date) -> dict[str, int]:
    rows = db.execute(
        select(DailyAnswer.situation_id, DailyAnswer.option_index).where(
            DailyAnswer.chat_id == chat_id, DailyAnswer.day == day
        )
    ).all()
    return {situation_id: option_index for situation_id, option_index in rows}


def next_unanswered(db: Session, chat_id: int, day: date) -> tuple[int, Situation] | None:
    """(1 dan boshlangan tartib raqami, vaziyat) yoki hammasiga javob berilgan bo'lsa None."""
    done = answered_ids(db, chat_id, day)
    for number, situation in enumerate(situations_for(day), start=1):
        if situation.id not in done:
            return number, situation
    return None


@dataclass(frozen=True)
class AnswerOutcome:
    situation: Situation
    number: int
    option_index: int
    already: bool


def record_answer(
    db: Session, *, chat_id: int, situation_id: str, option_index: int, day: date
) -> AnswerOutcome | None:
    """Javobni saqlaydi. Vaziyat bugungi emas yoki variant noto'g'ri bo'lsa None."""
    todays = situations_for(day)
    number = next((pos for pos, item in enumerate(todays, start=1) if item.id == situation_id), None)
    if number is None:
        return None
    situation = todays[number - 1]
    if not 0 <= option_index < len(situation.options):
        return None
    existing = db.scalar(
        select(DailyAnswer).where(
            DailyAnswer.chat_id == chat_id, DailyAnswer.day == day, DailyAnswer.situation_id == situation_id
        )
    )
    if existing is not None:
        return AnswerOutcome(situation, number, existing.option_index, already=True)
    subscriber = get_subscriber(db, chat_id)
    try:
        # Tugma ikki marta tez bosilsa ikkinchi so'rov noyoblik cheklovidan qaytadi.
        with db.begin_nested():
            db.add(
                DailyAnswer(
                    chat_id=chat_id,
                    day=day,
                    situation_id=situation_id,
                    option_index=option_index,
                    result_type=subscriber.result_type if subscriber else None,
                )
            )
    except IntegrityError:
        stored = db.scalar(
            select(DailyAnswer.option_index).where(
                DailyAnswer.chat_id == chat_id,
                DailyAnswer.day == day,
                DailyAnswer.situation_id == situation_id,
            )
        )
        return AnswerOutcome(situation, number, stored if stored is not None else option_index, already=True)
    return AnswerOutcome(situation, number, option_index, already=False)


@dataclass(frozen=True)
class Stats:
    total: int
    counts: tuple[int, ...]
    same_type_total: int
    same_type_counts: tuple[int, ...]


def situation_stats(db: Session, *, day: date, situation: Situation, result_type: str | None) -> Stats:
    rows = db.execute(
        select(DailyAnswer.option_index, DailyAnswer.result_type, func.count(DailyAnswer.id))
        .where(DailyAnswer.day == day, DailyAnswer.situation_id == situation.id)
        .group_by(DailyAnswer.option_index, DailyAnswer.result_type)
    ).all()
    size = len(situation.options)
    counts = [0] * size
    same = [0] * size
    for option_index, answer_type, count in rows:
        if 0 <= option_index < size:
            counts[option_index] += count
            if result_type and answer_type == result_type:
                same[option_index] += count
    return Stats(sum(counts), tuple(counts), sum(same), tuple(same))


def streak(db: Session, chat_id: int, today: date) -> int:
    """Ketma-ket javob berilgan kunlar. Bugun hali javob bo'lmasa, kechadan sanaladi."""
    days = set(
        db.scalars(
            select(DailyAnswer.day)
            .where(DailyAnswer.chat_id == chat_id, DailyAnswer.day >= today - timedelta(days=400))
            .distinct()
        ).all()
    )
    cursor = today if today in days else today - timedelta(days=1)
    count = 0
    while cursor in days:
        count += 1
        cursor -= timedelta(days=1)
    return count


# --- Admin ko'rsatkichlari ---


@dataclass(frozen=True)
class AdminStats:
    active: int
    stopped: int
    answered_today: int
    answered_7d: int
    # Kamida 7 kun oldin obuna bo'lganlardan nechtasi 7-kundan keyin ham javob bergan.
    d7_base: int
    d7_returned: int
    last_days: tuple[tuple[date, int], ...]

    @property
    def d7_rate(self) -> int | None:
        return round(self.d7_returned * 100 / self.d7_base) if self.d7_base else None


def admin_stats(db: Session, today: date | None = None, *, days: int = 14) -> AdminStats:
    day = today or local_today()
    subscribers = db.execute(
        select(DailySubscriber.chat_id, DailySubscriber.enabled, DailySubscriber.created_at)
    ).all()
    active = sum(1 for _chat, enabled, _created in subscribers if enabled)

    since = day - timedelta(days=max(days, 7) - 1)
    per_day = dict(
        db.execute(
            select(DailyAnswer.day, func.count(func.distinct(DailyAnswer.chat_id)))
            .where(DailyAnswer.day >= since)
            .group_by(DailyAnswer.day)
        ).all()
    )
    week_start = day - timedelta(days=6)
    answered_7d = (
        db.scalar(select(func.count(func.distinct(DailyAnswer.chat_id))).where(DailyAnswer.day >= week_start))
        or 0
    )

    last_day_by_chat = dict(
        db.execute(select(DailyAnswer.chat_id, func.max(DailyAnswer.day)).group_by(DailyAnswer.chat_id)).all()
    )
    d7_base = d7_returned = 0
    for chat_id, _enabled, created_at in subscribers:
        joined = created_at.astimezone(TASHKENT_TZ).date() if created_at.tzinfo else created_at.date()
        if (day - joined).days < 7:
            continue
        d7_base += 1
        last = last_day_by_chat.get(chat_id)
        if last is not None and (last - joined).days >= 7:
            d7_returned += 1

    window = tuple(
        (day - timedelta(days=offset), int(per_day.get(day - timedelta(days=offset), 0)))
        for offset in range(days)
    )
    return AdminStats(
        active=active,
        stopped=len(subscribers) - active,
        answered_today=int(per_day.get(day, 0)),
        answered_7d=int(answered_7d),
        d7_base=d7_base,
        d7_returned=d7_returned,
        last_days=window,
    )


# --- Seriya mukofotlari ---
#
# Zinapoya: har 7 kunda haftalik hisobot (bepul); 7-kun — 3 kunlik premium (ta'mini
# tottirish); 14-kun — premiumga chegirma (sotib olishga undash). Har biri bir marta.
# Pul to'lagan foydalanuvchiga vaqtli premium va chegirma berilmaydi — ma'nosi yo'q.

TRIAL_STREAK = 7
TRIAL_DAYS = 3
DISCOUNT_STREAK = 14
DISCOUNT_PERCENT = 30
DISCOUNT_DAYS = 7
REPORT_EVERY = 7


@dataclass(frozen=True)
class Reward:
    trial_days: int = 0
    discount_percent: int = 0
    discount_until: datetime | None = None
    # Natija havolasi faqat shu Telegram akkauntga biriktirilgan sessiya uchun beriladi:
    # obuna ommaviy share kod orqali ham bo'lishi mumkin, begonaga havola yuborilmaydi.
    session_token: str | None = None


def grant_streak_rewards(
    db: Session, chat_id: int, streak_days: int, *, now: datetime | None = None
) -> Reward:
    """Kun yakunida chaqiriladi. Commit qilmaydi."""
    moment = now or utcnow()
    subscriber = get_subscriber(db, chat_id)
    if subscriber is None or subscriber.session_id is None:
        return Reward()
    session = db.get(PersonalityTestSession, subscriber.session_id)
    if session is None or session.is_premium:
        return Reward()
    token = session.token if session.telegram_user_id == chat_id else None

    if streak_days >= TRIAL_STREAK and subscriber.trial_granted_at is None:
        current = as_utc(session.premium_until)
        base = current if current is not None and current > moment else moment
        session.premium_until = base + timedelta(days=TRIAL_DAYS)
        subscriber.trial_granted_at = moment
        db.flush()
        return Reward(trial_days=TRIAL_DAYS, session_token=token)

    if streak_days >= DISCOUNT_STREAK and subscriber.discount_until is None:
        subscriber.discount_until = moment + timedelta(days=DISCOUNT_DAYS)
        db.flush()
        return Reward(
            discount_percent=DISCOUNT_PERCENT, discount_until=subscriber.discount_until, session_token=token
        )
    return Reward()


def discount_percent_for_session(db: Session, session_id: int, *, now: datetime | None = None) -> int:
    moment = now or utcnow()
    until = db.scalar(
        select(DailySubscriber.discount_until)
        .where(DailySubscriber.session_id == session_id, DailySubscriber.discount_until.is_not(None))
        .order_by(DailySubscriber.discount_until.desc())
        .limit(1)
    )
    until = as_utc(until)
    return DISCOUNT_PERCENT if until is not None and until > moment else 0


def premium_price_for_session(
    db: Session, session_id: int | None, base_price: int, *, now: datetime | None = None
) -> int:
    """Seriya chegirmasini hisobga olgan narx (100 so'mga yaxlitlanadi)."""
    if not session_id:
        return base_price
    percent = discount_percent_for_session(db, session_id, now=now)
    if not percent:
        return base_price
    return max(100, round(base_price * (100 - percent) / 100 / 100) * 100)


@dataclass(frozen=True)
class WeeklyReport:
    answers: int
    matched: int
    strongest_pole: str | None
    surprise_pole: str | None
    surprise_count: int

    @property
    def matched_percent(self) -> int:
        return round(self.matched * 100 / self.answers) if self.answers else 0


def weekly_report(db: Session, chat_id: int, today: date, result_type: str | None) -> WeeklyReport | None:
    """So'nggi 7 kun javoblari bo'yicha: tipga moslik, eng ko'p tanlangan va kutilmagan tomon."""
    rows = db.execute(
        select(DailyAnswer.situation_id, DailyAnswer.option_index).where(
            DailyAnswer.chat_id == chat_id,
            DailyAnswer.day >= today - timedelta(days=6),
            DailyAnswer.day <= today,
        )
    ).all()
    poles: list[str] = []
    for situation_id, option_index in rows:
        situation = find_situation(situation_id)
        if situation is not None and 0 <= option_index < len(situation.options):
            poles.append(situation.options[option_index][1])
    if not poles:
        return None
    counts = {pole: poles.count(pole) for pole in set(poles)}
    own = set((result_type or "").lower())
    matched = sum(count for pole, count in counts.items() if pole in own)
    strongest = max(counts, key=lambda pole: (counts[pole], pole in own))
    others = {pole: count for pole, count in counts.items() if own and pole not in own}
    surprise = max(others, key=others.__getitem__) if others else None
    return WeeklyReport(
        answers=len(poles),
        matched=matched if own else 0,
        strongest_pole=strongest,
        surprise_pole=surprise,
        surprise_count=others.get(surprise, 0) if surprise else 0,
    )
