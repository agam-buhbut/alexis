from pathlib import Path

import pytest

from alexis.ingest.errors import DropPathError
from alexis.ingest.scanner import parse_drop_path, scan


def make(root: Path, relative: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"not really video")
    return path


def test_parses_series_season_episode_and_title(tmp_path: Path) -> None:
    path = make(tmp_path, "The Wire/S01E02 - The Detail.mp4")
    item = parse_drop_path(path, tmp_path)
    assert (item.series, item.season, item.episode) == ("The Wire", 1, 2)
    assert item.title == "The Detail"


def test_title_is_optional(tmp_path: Path) -> None:
    item = parse_drop_path(make(tmp_path, "Show/S03E11.mkv"), tmp_path)
    assert (item.season, item.episode, item.title) == (3, 11, None)


def test_rejects_file_without_series_directory(tmp_path: Path) -> None:
    with pytest.raises(DropPathError):
        parse_drop_path(make(tmp_path, "S01E01.mp4"), tmp_path)


def test_rejects_unparseable_filename(tmp_path: Path) -> None:
    with pytest.raises(DropPathError):
        parse_drop_path(make(tmp_path, "Show/episode one.mp4"), tmp_path)


def test_scan_separates_good_from_bad_and_ignores_non_media(tmp_path: Path) -> None:
    make(tmp_path, "Show/S01E01 - Pilot.mp4")
    make(tmp_path, "Show/notes.txt")
    make(tmp_path, "Show/mystery file.mp4")

    items, rejected = scan(tmp_path)

    assert [i.episode for i in items] == [1]
    assert [p.name for p, _ in rejected] == ["mystery file.mp4"]


def test_scan_of_missing_folder_is_empty(tmp_path: Path) -> None:
    assert scan(tmp_path / "nope") == ([], [])
