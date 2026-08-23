"""Catalog schema: series, seasons, episodes.

Revision ID: 0001
Revises:
"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

EPISODE_STATUS = sa.Enum(
    "PENDING", "TRANSCODING", "READY", "FAILED", name="episodestatus"
)


def upgrade() -> None:
    op.create_table(
        "series",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("title", sa.String(200), nullable=False, unique=True),
    )
    op.create_table(
        "seasons",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("series_id", sa.Integer, sa.ForeignKey("series.id"), nullable=False),
        sa.Column("number", sa.Integer, nullable=False),
        sa.UniqueConstraint("series_id", "number"),
    )
    op.create_table(
        "episodes",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("season_id", sa.Integer, sa.ForeignKey("seasons.id"), nullable=False),
        sa.Column("number", sa.Integer, nullable=False),
        sa.Column("title", sa.String(200), nullable=True),
        sa.Column("source_path", sa.String(1000), nullable=False, unique=True),
        sa.Column("status", EPISODE_STATUS, nullable=False),
        sa.Column("error", sa.String(1000), nullable=True),
        sa.Column("manifest_key", sa.String(1000), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("season_id", "number"),
    )


def downgrade() -> None:
    op.drop_table("episodes")
    op.drop_table("seasons")
    op.drop_table("series")
    EPISODE_STATUS.drop(op.get_bind(), checkfirst=True)
