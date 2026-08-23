"""ffmpeg wrapper producing a DASH package from a source file.

One ffmpeg invocation emits every rung of the ladder plus the MPD manifest, so
the renditions share a keyframe layout and the player can switch between them
cleanly at segment boundaries.
"""

import subprocess
from pathlib import Path

from alexis.config import LADDER, SEGMENT_SECONDS
from alexis.ingest.errors import TranscodeError

MANIFEST_NAME = "manifest.mpd"

# ponytail: the source is assumed to carry one video and one audio stream, which
# holds for anything a course would hand out. Multi-audio and subtitle tracks
# need per-stream mapping here and an adaptation set each.


def build_command(source: Path, out_dir: Path) -> list[str]:
    """Assemble the ffmpeg command for the full ladder."""
    command = ["ffmpeg", "-y", "-i", str(source)]

    for _ in LADDER:
        command += ["-map", "0:v:0"]
    command += ["-map", "0:a:0"]

    for index, rung in enumerate(LADDER):
        command += [
            f"-b:v:{index}",
            rung["bitrate"],
            f"-s:v:{index}",
            f"{rung['width']}x{rung['height']}",
        ]

    command += [
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        # Fixed GOP aligned to the segment length: every segment starts on a
        # keyframe, which is what makes mid-stream rendition switching possible.
        "-g",
        str(SEGMENT_SECONDS * 24),
        "-keyint_min",
        str(SEGMENT_SECONDS * 24),
        "-sc_threshold",
        "0",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-use_timeline",
        "1",
        "-use_template",
        "1",
        "-seg_duration",
        str(SEGMENT_SECONDS),
        "-adaptation_sets",
        "id=0,streams=v id=1,streams=a",
        "-f",
        "dash",
        str(out_dir / MANIFEST_NAME),
    ]
    return command


def transcode(source: Path, out_dir: Path) -> Path:
    """Transcode `source` into a DASH package under `out_dir`.

    Returns:
        Path to the generated MPD manifest.

    Raises:
        TranscodeError: ffmpeg is missing, or exited non-zero.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        result = subprocess.run(
            build_command(source, out_dir),
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError as exc:
        raise TranscodeError("ffmpeg is not installed") from exc

    if result.returncode != 0:
        # ffmpeg is verbose; the tail carries the actual failure.
        raise TranscodeError(
            f"ffmpeg exited {result.returncode}: {result.stderr.strip()[-500:]}"
        )

    manifest = out_dir / MANIFEST_NAME
    if not manifest.is_file():
        raise TranscodeError("ffmpeg reported success but wrote no manifest")
    return manifest
