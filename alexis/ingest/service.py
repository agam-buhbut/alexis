"""Ingest orchestration: drop folder -> catalog rows -> DASH package in MinIO."""

import logging
import tempfile
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from alexis.catalog.models import Episode, EpisodeStatus, Season, Series
from alexis.db import SessionLocal
from alexis.ingest.errors import IngestError
from alexis.ingest.scanner import DropItem
from alexis.ingest.transcode import MANIFEST_NAME, transcode
from alexis.storage import ensure_bucket, upload_dir

logger = logging.getLogger(__name__)


def register(session: Session, item: DropItem) -> Episode:
    """Create the series/season/episode rows for a drop item, if absent.

    Rescanning the drop folder is idempotent: an episode already registered from
    the same source path is returned untouched.
    """
    existing = session.scalar(
        select(Episode).where(Episode.source_path == str(item.path))
    )
    if existing is not None:
        return existing

    series = session.scalar(select(Series).where(Series.title == item.series))
    if series is None:
        series = Series(title=item.series)
        session.add(series)
        session.flush()

    season = session.scalar(
        select(Season).where(
            Season.series_id == series.id, Season.number == item.season
        )
    )
    if season is None:
        season = Season(series_id=series.id, number=item.season)
        session.add(season)
        session.flush()

    episode = Episode(
        season_id=season.id,
        number=item.episode,
        title=item.title,
        source_path=str(item.path),
        status=EpisodeStatus.PENDING,
    )
    session.add(episode)
    session.commit()
    return episode


def process(episode_id: int) -> None:
    """Transcode one registered episode and publish it.

    Runs detached from the request that triggered it, so it owns its own session
    and never raises into the caller: failures are recorded on the episode row.
    """
    with SessionLocal() as session:
        episode = session.get(Episode, episode_id)
        if episode is None or episode.status is EpisodeStatus.READY:
            return

        episode.status = EpisodeStatus.TRANSCODING
        episode.error = None
        session.commit()

        try:
            with tempfile.TemporaryDirectory() as tmp:
                out_dir = Path(tmp)
                transcode(Path(episode.source_path), out_dir)
                prefix = f"episodes/{episode.id}"
                ensure_bucket()
                upload_dir(out_dir, prefix)
            episode.manifest_key = f"{prefix}/{MANIFEST_NAME}"
            episode.status = EpisodeStatus.READY
        except (IngestError, OSError) as exc:
            logger.exception("ingest failed for episode %s", episode_id)
            episode.status = EpisodeStatus.FAILED
            episode.error = str(exc)[:1000]
        session.commit()
