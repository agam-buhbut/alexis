"""Discovery of media in the drop folder.

Convention, relative to DROP_DIR:

    <Series Name>/S01E02 - <Episode Title>.mp4

The episode title is optional; the series, season and episode numbers are not.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from alexis.config import DROP_DIR
from alexis.ingest.errors import DropPathError

SOURCE_SUFFIXES = frozenset({".mp4", ".mkv", ".mov"})

_STEM = re.compile(
    r"^S(?P<season>\d{1,3})E(?P<episode>\d{1,3})(?:\s*-\s*(?P<title>.+))?$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class DropItem:
    """One source file, resolved to its place in the catalog."""

    path: Path
    series: str
    season: int
    episode: int
    title: str | None


def parse_drop_path(path: Path, root: Path = DROP_DIR) -> DropItem:
    """Resolve a dropped file to catalog coordinates.

    Args:
        path: The source file, inside `root`.
        root: The drop folder the path is relative to.

    Returns:
        The parsed drop item.

    Raises:
        DropPathError: The path is outside `root`, is not nested in a series
            directory, or its filename does not follow the convention.
    """
    try:
        relative = path.resolve().relative_to(root.resolve())
    except ValueError as exc:
        raise DropPathError(f"{path} is outside the drop folder {root}") from exc

    if len(relative.parts) != 2:
        raise DropPathError(
            f"expected <Series Name>/<file>, got {relative} "
            f"({len(relative.parts)} path segments)"
        )

    series, filename = relative.parts
    match = _STEM.match(Path(filename).stem.strip())
    if match is None:
        raise DropPathError(f"{filename} does not match 'S01E02 - Title'")

    title = match.group("title")
    return DropItem(
        path=path,
        series=series.strip(),
        season=int(match.group("season")),
        episode=int(match.group("episode")),
        title=title.strip() if title else None,
    )


def scan(root: Path = DROP_DIR) -> tuple[list[DropItem], list[tuple[Path, str]]]:
    """Walk the drop folder.

    Returns:
        A pair of (parsed items, rejected paths with the reason). Rejections are
        returned rather than raised so one badly named file cannot block a batch.
    """
    if not root.is_dir():
        return [], []

    items: list[DropItem] = []
    rejected: list[tuple[Path, str]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SOURCE_SUFFIXES:
            continue
        try:
            items.append(parse_drop_path(path, root))
        except DropPathError as exc:
            rejected.append((path, str(exc)))
    return items, rejected
