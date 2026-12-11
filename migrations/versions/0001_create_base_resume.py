"""create base resume

Revision ID: 0001
Revises:
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "base_resume",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("content", JSONB),
        sa.Column("source_text", sa.Text),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("id = 1", name="base_resume_single_row"),
    )


def downgrade() -> None:
    op.drop_table("base_resume")
