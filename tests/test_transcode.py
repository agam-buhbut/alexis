from pathlib import Path

from alexis.config import LADDER, SEGMENT_SECONDS
from alexis.ingest.transcode import build_command


def test_command_maps_one_video_stream_per_rung() -> None:
    command = build_command(Path("in.mp4"), Path("/out"))
    assert command.count("0:v:0") == len(LADDER)
    assert "0:a:0" in command


def test_command_sets_size_and_bitrate_for_every_rung() -> None:
    command = build_command(Path("in.mp4"), Path("/out"))
    for index, rung in enumerate(LADDER):
        assert command[command.index(f"-b:v:{index}") + 1] == rung["bitrate"]
        assert (
            command[command.index(f"-s:v:{index}") + 1]
            == f"{rung['width']}x{rung['height']}"
        )


def test_keyframe_interval_matches_segment_length() -> None:
    """Segments must start on keyframes or the player cannot switch renditions."""
    command = build_command(Path("in.mp4"), Path("/out"))
    gop = command[command.index("-g") + 1]
    assert gop == command[command.index("-keyint_min") + 1]
    assert int(gop) % SEGMENT_SECONDS == 0


def test_outputs_dash_manifest() -> None:
    command = build_command(Path("in.mp4"), Path("/out"))
    assert command[-3:] == ["-f", "dash", "/out/manifest.mpd"]
