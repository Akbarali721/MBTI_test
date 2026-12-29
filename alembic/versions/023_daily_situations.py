"""Kunlik vaziyatlar: obunachilar va javoblar

Revision ID: 023_daily_situations
Revises: 022_result_user_feedback
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "023_daily_situations"
down_revision: str | None = "022_result_user_feedback"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "daily_subscribers",
        sa.Column("chat_id", sa.BigInteger(), autoincrement=False, nullable=False),
        sa.Column("session_id", sa.Integer(), nullable=True),
        sa.Column("result_type", sa.String(length=4), nullable=True),
        sa.Column("enabled", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["session_id"], ["personality_test_sessions.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("chat_id"),
    )
    op.create_table(
        "daily_answers",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("chat_id", sa.BigInteger(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("situation_id", sa.String(length=16), nullable=False),
        sa.Column("option_index", sa.Integer(), nullable=False),
        sa.Column("result_type", sa.String(length=4), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("chat_id", "day", "situation_id", name="uq_daily_answer"),
    )
    op.create_index("ix_daily_answers_chat_id", "daily_answers", ["chat_id"], unique=False)
    op.create_index("ix_daily_answers_day_situation", "daily_answers", ["day", "situation_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_daily_answers_day_situation", table_name="daily_answers")
    op.drop_index("ix_daily_answers_chat_id", table_name="daily_answers")
    op.drop_table("daily_answers")
    op.drop_table("daily_subscribers")
