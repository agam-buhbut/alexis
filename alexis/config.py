"""Runtime configuration, read from the environment.

Defaults point at the docker-compose stack from a host shell, so a developer can
run the API locally against containerised infrastructure.
"""

import os
from pathlib import Path

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg://alexis:alexis@localhost:5432/alexis"
)
DROP_DIR = Path(os.environ.get("DROP_DIR", "drop"))

S3_ENDPOINT = os.environ.get("S3_ENDPOINT", "http://localhost:9000")
S3_ACCESS_KEY = os.environ.get("S3_ACCESS_KEY", "alexis")
S3_SECRET_KEY = os.environ.get("S3_SECRET_KEY", "alexis-dev-secret")
S3_BUCKET = os.environ.get("S3_BUCKET", "media")

# The rendition ladder. Two rungs is enough for the client to demonstrate an ABR
# switch without a classroom waiting on a 4K transcode.
LADDER = (
    {"height": 480, "width": 854, "bitrate": "1200k"},
    {"height": 1080, "width": 1920, "bitrate": "4500k"},
)
SEGMENT_SECONDS = 4
