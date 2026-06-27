"""Connection config and shared resources for the ICEYE Open Data catalog."""
from pathlib import Path

import boto3
from botocore import UNSIGNED
from botocore.config import Config

BUCKET = "iceye-open-data-catalog"
REGION = "us-west-2"
BASE_URL = f"https://{BUCKET}.s3.{REGION}.amazonaws.com"

# Public S3 client — the bucket is anonymously readable.
s3 = boto3.client(
    "s3",
    region_name=REGION,
    config=Config(signature_version=UNSIGNED),
)


def repo_root() -> Path:
    """Walk upward from the cwd until a directory containing pyproject.toml is found."""
    p = Path.cwd()
    while p != p.parent:
        if (p / "pyproject.toml").exists():
            return p
        p = p.parent
    return Path.cwd()


CACHE_DIR = repo_root() / "iceye_cache"
CACHE_DIR.mkdir(exist_ok=True)
