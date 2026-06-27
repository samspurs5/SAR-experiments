"""STAC metadata access for catalog scenes."""
import json

from .config import BUCKET, s3


def fetch_stac(scene_prefix: str, product: str | None = None) -> dict:
    """Download and parse the STAC JSON item for a scene.

    If ``product`` is given (e.g. "GRD", "SLC", "QLK") that item is fetched
    directly. If ``product`` is None, the GRD, QLK and SLC items are tried in
    order and the first that exists is returned.
    """
    scene_id = scene_prefix.rstrip("/").split("/")[-1]
    products_to_try = [product] if product else ["GRD", "QLK", "SLC"]
    for prod in products_to_try:
        key = f"{scene_prefix}{scene_id}_{prod}.json"
        try:
            resp = s3.get_object(Bucket=BUCKET, Key=key)
            return json.loads(resp["Body"].read())
        except Exception:
            continue
    raise FileNotFoundError(
        f"No STAC JSON found for {scene_prefix} (products tried: {products_to_try})"
    )
