"""Listing helpers for browsing the catalog's prefix/object hierarchy."""
from .config import BUCKET, s3


def list_prefixes(prefix: str, delimiter: str = "/") -> list[str]:
    """Return common-prefix entries (sub-folders) directly under ``prefix``."""
    resp = s3.list_objects_v2(Bucket=BUCKET, Prefix=prefix, Delimiter=delimiter)
    return [cp["Prefix"] for cp in resp.get("CommonPrefixes", [])]


def list_objects(prefix: str) -> list[dict]:
    """Return all non-empty object keys and their sizes (MB) under ``prefix``."""
    resp = s3.list_objects_v2(Bucket=BUCKET, Prefix=prefix)
    return [
        {"key": obj["Key"], "size_mb": obj["Size"] / 1e6}
        for obj in resp.get("Contents", [])
        if obj["Size"] > 0
    ]
