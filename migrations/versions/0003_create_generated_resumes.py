"""create generated resumes

Revision ID: 0003
Revises: 0002
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "generated_resumes",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("job_posting_id", sa.Integer, sa.ForeignKey("job_postings.id"), nullable=False),
        sa.Column("language", sa.String(2), nullable=False),
        sa.Column("content", JSONB, nullable=False),
        sa.Column("score_before", sa.Integer, nullable=False),
        sa.Column("score_after", sa.Integer, nullable=False),
        sa.Column("missing_terms", JSONB, nullable=False),
        sa.Column("file_name", sa.String(200), nullable=False),
        sa.Column("pdf", sa.LargeBinary, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("language IN ('pt', 'en')", name="generated_resumes_language"),
        sa.CheckConstraint("score_before BETWEEN 0 AND 100", name="generated_resumes_score_before"),
        sa.CheckConstraint("score_after BETWEEN 0 AND 100", name="generated_resumes_score_after"),
    )
    op.create_index("generated_resumes_job_posting", "generated_resumes", ["job_posting_id"])


def downgrade() -> None:
    op.drop_table("generated_resumes")
