from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from alexis.catalog.models import Episode, EpisodeStatus, Series
from alexis.db import Base
from alexis.ingest.scanner import DropItem
from alexis.ingest.service import register


@pytest.fixture(name="session")
def session_fixture() -> Session:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def item(episode: int, path: str) -> DropItem:
    return DropItem(
        path=Path(path), series="Show", season=1, episode=episode, title=None
    )


def test_register_creates_the_hierarchy(session: Session) -> None:
    episode = register(session, item(1, "/drop/Show/S01E01.mp4"))
    assert episode.status is EpisodeStatus.PENDING
    assert session.query(Series).one().title == "Show"


def test_rescanning_the_same_file_does_not_duplicate(session: Session) -> None:
    first = register(session, item(1, "/drop/Show/S01E01.mp4"))
    second = register(session, item(1, "/drop/Show/S01E01.mp4"))
    assert first.id == second.id
    assert session.query(Episode).count() == 1


def test_second_episode_reuses_series_and_season(session: Session) -> None:
    register(session, item(1, "/drop/Show/S01E01.mp4"))
    register(session, item(2, "/drop/Show/S01E02.mp4"))
    assert session.query(Series).count() == 1
    assert session.query(Episode).count() == 2
