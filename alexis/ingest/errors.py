"""Ingest error types.

Every module raises from a package base so a caller can catch the whole module's
failures without reaching for bare `Exception`.
"""


class IngestError(Exception):
    """Base class for ingest failures."""


class DropPathError(IngestError):
    """A dropped file does not follow the naming convention."""


class TranscodeError(IngestError):
    """ffmpeg failed to produce a DASH package."""
