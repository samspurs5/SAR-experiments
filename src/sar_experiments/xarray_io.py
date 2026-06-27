"""Load catalog scenes as georeferenced xarray DataArrays."""
import numpy as np
import rasterio
import xarray as xr
from rasterio.enums import Resampling

from .config import BASE_URL
from .stac import fetch_stac


def load_sar_dataarray(scene_prefix, product="GRD", downsample=8):
    """Stream a COG overview and return a georeferenced ``xr.DataArray``.

    Dims are (latitude, longitude); coordinates come from the STAC bbox and
    selected SAR metadata is attached as ``attrs``.
    """
    scene_id = scene_prefix.rstrip("/").split("/")[-1]
    key = f"{scene_prefix}{scene_id}_{product}.tif"
    url = f"/vsicurl/{BASE_URL}/{key}"
    stac = fetch_stac(scene_prefix, product)
    props = stac["properties"]
    bbox = stac["bbox"]  # [west, south, east, north]

    with rasterio.Env(AWS_NO_SIGN_REQUEST="YES", GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
        with rasterio.open(url) as src:
            h_out = src.height // downsample
            w_out = src.width // downsample
            data = src.read(1, out_shape=(h_out, w_out), resampling=Resampling.average)

    lats = np.linspace(bbox[3], bbox[1], h_out)
    lons = np.linspace(bbox[0], bbox[2], w_out)

    da = xr.DataArray(
        data.astype(np.float32),
        dims=["latitude", "longitude"],
        coords={"latitude": lats, "longitude": lons},
        name="intensity",
        attrs={
            "scene_id": scene_id,
            "platform": props["platform"],
            "datetime": props["datetime"][:19] + "Z",
            "instrument_mode": props["sar:instrument_mode"],
            "product_type": props["sar:product_type"],
            "polarization": props["sar:polarizations"][0],
            "resolution_m": f"{props['sar:resolution_range']:.1f} × {props['sar:resolution_azimuth']:.1f}",
            "incidence_deg": round(props["view:incidence_angle"], 2),
            "crs": props.get("proj:code", "EPSG:4326"),
            "units": "digital_number",
            "long_name": f"SAR {product} intensity",
        },
    )
    da.latitude.attrs = {"units": "degrees_north", "long_name": "Latitude"}
    da.longitude.attrs = {"units": "degrees_east", "long_name": "Longitude"}
    return da
