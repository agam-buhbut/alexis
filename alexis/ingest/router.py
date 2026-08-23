"""Admin ingest API.

# ponytail: transcoding runs in the API process via BackgroundTasks. That is
# deliberate for teaching -- it makes the failure mode visible (a long transcode
# starves the API), which motivates moving to a real queue and worker pool.
"""

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from alexis.db import get_session
from alexis.ingest.scanner import scan
from alexis.ingest.service import process, register

router = APIRouter(prefix="/admin/ingest", tags=["ingest"])


class QueuedEpisode(BaseModel):
    """An episode registered and handed to a background transcode."""

    episode_id: int
    series: str
    season: int
    episode: int
    source: str


class Rejection(BaseModel):
    """A dropped file that did not match the naming convention."""

    source: str
    reason: str


class ScanResult(BaseModel):
    """Outcome of one sweep of the drop folder."""

    queued: list[QueuedEpisode]
    rejected: list[Rejection]


@router.post("/scan", response_model=ScanResult)
def scan_drop_folder(
    background: BackgroundTasks,
    session: Annotated[Session, Depends(get_session)],
) -> ScanResult:
    """Register everything in the drop folder and transcode what is not ready."""
    items, rejected = scan()

    queued: list[QueuedEpisode] = []
    for item in items:
        episode = register(session, item)
        background.add_task(process, episode.id)
        queued.append(
            QueuedEpisode(
                episode_id=episode.id,
                series=item.series,
                season=item.season,
                episode=item.episode,
                source=str(item.path),
            )
        )

    return ScanResult(
        queued=queued,
        rejected=[Rejection(source=str(p), reason=r) for p, r in rejected],
    )
