"""Kunlik vaziyatlar: obunachilar va ularning javoblari.

Obuna faqat foydalanuvchining o'zi rozilik bergandan keyin yoziladi (natija
sahifasidagi tugma yoki botdagi tugma). `result_type` shu yerda saqlanadi, chunki
"siz kabi «Usta»lar nima tanladi" statistikasi har javobda kerak bo'ladi.
"""

from datetime import date, datetime, timezone

from sqlalchemy import (
    BigInteger,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    func,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class DailySubscriber(Base):
    __tablename__ = "daily_subscribers"

    # Telegram chat ID si (shaxsiy chatda foydalanuvchi ID si bilan bir xil).
    chat_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    session_id: Mapped[int | None] = mapped_column(
        ForeignKey("personality_test_sessions.id", ondelete="SET NULL"), nullable=True
    )
    result_type: Mapped[str | None] = mapped_column(String(4), nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())
    # Seriya mukofotlari: har biri bir marta beriladi.
    trial_granted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    discount_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class DailyAnswer(Base):
    __tablename__ = "daily_answers"
    __table_args__ = (
        UniqueConstraint("chat_id", "day", "situation_id", name="uq_daily_answer"),
        # Statistika: "bugun shu vaziyatga kim nima javob berdi".
        Index("ix_daily_answers_day_situation", "day", "situation_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    chat_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    # Toshkent vaqti bo'yicha sana — seriya va "bugungi" statistika shu bilan hisoblanadi.
    day: Mapped[date] = mapped_column(Date, nullable=False)
    situation_id: Mapped[str] = mapped_column(String(16), nullable=False)
    option_index: Mapped[int] = mapped_column(Integer, nullable=False)
    result_type: Mapped[str | None] = mapped_column(String(4), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
