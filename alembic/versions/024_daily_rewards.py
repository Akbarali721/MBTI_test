"""Kunlik vaziyatlar: seriya mukofotlari (vaqtli premium va chegirma)

Revision ID: 024_daily_rewards
Revises: 023_daily_situations
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "024_daily_rewards"
down_revision: Union[str, None] = "023_daily_situations"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("daily_subscribers") as batch:
        batch.add_column(sa.Column("trial_granted_at", sa.DateTime(timezone=True), nullable=True))
        batch.add_column(sa.Column("discount_until", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("daily_subscribers") as batch:
        batch.drop_column("discount_until")
        batch.drop_column("trial_granted_at")
