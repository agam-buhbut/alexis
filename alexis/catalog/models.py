"""Catalog schema: series -> season -> episode.

The full hierarchy exists from the first slice because episode-level progress
sync depends on it later, and reshaping a populated schema mid-course is a worse
lesson than carrying two extra tables early.
"""

import enum
from datetime import UTC, datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from alexis.db import Base


class EpisodeStatus(enum.Enum):
    """Where an episode sits in the ingest pipeline."""

    PENDING = "pending"
    TRANSCODING = "transcoding"
    READY = "ready"
    FAILED = "failed"


class Series(Base):
    """A show. Films are modelled as a single-season, single-episode series."""

    __tablename__ = "series"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200), unique=True)

    seasons: Mapped[list["Season"]] = relationship(back_populates="series")


class Season(Base):
    """One season of a series."""

    __tablename__ = "seasons"
    __table_args__ = (UniqueConstraint("series_id", "number"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    series_id: Mapped[int] = mapped_column(ForeignKey("series.id"))
    number: Mapped[int] = mapped_column(Integer)

    series: Mapped[Series] = relationship(back_populates="seasons")
    episodes: Mapped[list["Episode"]] = relationship(back_populates="season")


class Episode(Base):
    """One episode, and the state of its ingest."""

    __tablename__ = "episodes"
    __table_args__ = (UniqueConstraint("season_id", "number"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    season_id: Mapped[int] = mapped_column(ForeignKey("seasons.id"))
    number: Mapped[int] = mapped_column(Integer)
    title: Mapped[str | None] = mapped_column(String(200), nullable=True)

    # The dropped file this episode came from. Unique so a rescan of the drop
    # folder is idempotent rather than duplicating the catalog.
    source_path: Mapped[str] = mapped_column(String(1000), unique=True)

    status: Mapped[EpisodeStatus] = mapped_column(
        Enum(EpisodeStatus), default=EpisodeStatus.PENDING
    )
    error: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    manifest_key: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )

    season: Mapped[Season] = relationship(back_populates="episodes")
