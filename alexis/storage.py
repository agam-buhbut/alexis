"""Object storage. MinIO locally, any S3-compatible store in production."""

import mimetypes
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

from alexis.config import S3_ACCESS_KEY, S3_BUCKET, S3_ENDPOINT, S3_SECRET_KEY


def client():
    """An S3 client pointed at the configured endpoint."""
    return boto3.client(
        "s3",
        endpoint_url=S3_ENDPOINT,
        aws_access_key_id=S3_ACCESS_KEY,
        aws_secret_access_key=S3_SECRET_KEY,
    )


def ensure_bucket() -> None:
    """Create the media bucket if it does not exist."""
    s3 = client()
    try:
        s3.head_bucket(Bucket=S3_BUCKET)
    except ClientError:
        # Any failure to reach the bucket is treated as "not there yet"; if the
        # store is genuinely unreachable, create_bucket raises and the caller
        # sees it.
        s3.create_bucket(Bucket=S3_BUCKET)


def upload_dir(local: Path, prefix: str) -> None:
    """Upload every file under `local` to `prefix`, preserving relative paths."""
    s3 = client()
    for path in sorted(local.rglob("*")):
        if not path.is_file():
            continue
        key = f"{prefix}/{path.relative_to(local).as_posix()}"
        content_type, _ = mimetypes.guess_type(path.name)
        s3.upload_file(
            str(path),
            S3_BUCKET,
            key,
            ExtraArgs={"ContentType": content_type or "application/octet-stream"},
        )
