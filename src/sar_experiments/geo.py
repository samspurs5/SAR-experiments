"""Geographic utilities for SAR scene bounding boxes."""
import math


def bbox_area_km2(bbox: list[float]) -> float:
    """Approximate area in km² for a WGS-84 [west, south, east, north] bbox."""
    west, south, east, north = bbox
    lat_mid = math.radians((south + north) / 2)
    km_per_deg_lat = 111.0
    km_per_deg_lon = 111.0 * math.cos(lat_mid)
    return abs(east - west) * km_per_deg_lon * abs(north - south) * km_per_deg_lat


def bbox_size_km(bbox: list[float]) -> tuple[float, float]:
    """Return (width_km, height_km) for a WGS-84 [west, south, east, north] bbox."""
    west, south, east, north = bbox
    lat_mid = math.radians((south + north) / 2)
    w_km = abs(east - west) * 111.0 * math.cos(lat_mid)
    h_km = abs(north - south) * 111.0
    return w_km, h_km
