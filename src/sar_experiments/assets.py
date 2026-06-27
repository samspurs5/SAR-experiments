"""Download PNG previews and full product files, with local caching."""
from pathlib import Path

from PIL import Image
from tqdm.auto import tqdm

from .config import BUCKET, CACHE_DIR, s3


def fetch_png(scene_prefix, suffix="QLK"):
    """Download a PNG asset (e.g. QLK or THM) for a scene, caching it under CACHE_DIR."""
    scene_id = scene_prefix.rstrip("/").split("/")[-1]
    key = f"{scene_prefix}{scene_id}_{suffix}.png"
    cache_path = CACHE_DIR / f"{scene_id}_{suffix}.png"

    if not cache_path.exists():
        print(f"Downloading {key.split('/')[-1]} …")
        obj = s3.get_object(Bucket=BUCKET, Key=key)
        data = obj["Body"].read()
        cache_path.write_bytes(data)
        print(f"  Saved to {cache_path} ({len(data)/1e6:.1f} MB)")
    else:
        print(f"Using cached {cache_path.name}")

    return Image.open(cache_path)


def download_product(scene_prefix, product="GRD", ext="tif", dest_dir=None):
    """Download a full product file with a progress bar; returns the local Path."""
    dest_dir = Path(dest_dir) if dest_dir is not None else CACHE_DIR
    scene_id = scene_prefix.rstrip("/").split("/")[-1]
    key = f"{scene_prefix}{scene_id}_{product}.{ext}"
    dest = dest_dir / f"{scene_id}_{product}.{ext}"

    if dest.exists():
        print(f"Already cached: {dest}")
        return dest

    head = s3.head_object(Bucket=BUCKET, Key=key)
    total_bytes = head["ContentLength"]

    print(f"Downloading {key.split('/')[-1]} ({total_bytes/1e6:.0f} MB) …")
    with tqdm(total=total_bytes, unit="B", unit_scale=True) as pbar:
        s3.download_file(
            Bucket=BUCKET,
            Key=key,
            Filename=str(dest),
            Callback=lambda n: pbar.update(n),
        )
    print(f"Saved to: {dest}")
    return dest
