"""Stream Cloud-Optimized GeoTIFF overviews from S3 via HTTP range requests."""
import numpy as np
import rasterio
from rasterio.enums import Resampling

from .config import BASE_URL
from .stac import fetch_stac


def load_cog_overview(scene_prefix, product="GRD", downsample=8):
    """Stream a COG overview and return ``(data, profile)``.

    ``profile`` is a dict with crs, dtype, width, height, bounds, overviews, nodata.
    """
    scene_id = scene_prefix.rstrip("/").split("/")[-1]
    key = f"{scene_prefix}{scene_id}_{product}.tif"
    url = f"/vsicurl/{BASE_URL}/{key}"

    with rasterio.Env(
        AWS_NO_SIGN_REQUEST="YES",
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
        CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
    ):
        with rasterio.open(url) as src:
            h_out = src.height // downsample
            w_out = src.width // downsample
            data = src.read(1, out_shape=(h_out, w_out), resampling=Resampling.average)
            profile = {
                "crs": str(src.crs),
                "dtype": str(src.dtypes[0]),
                "width": src.width,
                "height": src.height,
                "bounds": src.bounds,
                "overviews": src.overviews(1),
                "nodata": src.nodata,
            }
    return data, profile


def load_sar(scene_prefix, product="GRD", downsample=8):
    """Stream a COG overview and return ``(data, meta, lats, lons)``.

    ``data`` is float32 (h_out, w_out); ``meta`` is the STAC dict; ``lats`` runs
    north->south and ``lons`` west->east, derived from the STAC bbox.
    """
    scene_id = scene_prefix.rstrip("/").split("/")[-1]
    key = f"{scene_prefix}{scene_id}_{product}.tif"
    url = f"/vsicurl/{BASE_URL}/{key}"

    meta = fetch_stac(scene_prefix, product)
    bbox = meta["bbox"]  # [west, south, east, north]

    with rasterio.Env(AWS_NO_SIGN_REQUEST="YES", GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
        with rasterio.open(url) as src:
            h_out = src.height // downsample
            w_out = src.width // downsample
            data = src.read(1, out_shape=(h_out, w_out), resampling=Resampling.average)

    data = data.astype(np.float32)
    lats = np.linspace(bbox[3], bbox[1], h_out)
    lons = np.linspace(bbox[0], bbox[2], w_out)
    return data, meta, lats, lons
