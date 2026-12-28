"""Keep the reading position, bookmark, completion and note per browser and page."""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None


def upgrade() -> None:
    op.create_table(
        "study_entries",
        sa.Column("profile", sa.String(64), primary_key=True),
        sa.Column("key", sa.String(128), primary_key=True),
        sa.Column("progress", sa.Integer, nullable=False, server_default="0"),
        sa.Column("completed", sa.Boolean, nullable=False, server_default="0"),
        sa.Column("bookmarked", sa.Boolean, nullable=False, server_default="0"),
        sa.Column("note", sa.Text, nullable=False, server_default=""),
        sa.Column("anchor", sa.String(512), nullable=False, server_default=""),
        sa.Column("updated_at", sa.String(32), nullable=False),
        sa.CheckConstraint("progress BETWEEN 0 AND 100", name="progress_range"),
        sa.CheckConstraint("length(note) <= 5000", name="note_length"),
        sa.CheckConstraint("length(anchor) <= 512", name="anchor_length"),
    )


def downgrade() -> None:
    op.drop_table("study_entries")
