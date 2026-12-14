import math

from geopy.distance import great_circle

from app.core.constants import (
    EARTH_RADIUS_KM,
    MAX_LATITUDE,
    MAX_LONGITUDE,
    MIN_LATITUDE,
    MIN_LONGITUDE,
)

LonRange = tuple[float, float]

from app.core.logging import get_logger

logger = get_logger(__name__)

def great_circle_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance.s"""
    return great_circle((lat1, lon1), (lat2, lon2), radius=EARTH_RADIUS_KM).km


def bounding_box(lat: float, lon: float, distance_km: float) -> tuple[float, float, list[LonRange]]:
    """Box that fully contains the circle of `distance_km` around (lat, lon).

    Returns (min_lat, max_lat, lon_ranges). lon_ranges has two entries when the
    box crosses the ±180 meridian. Method: J. Matuschek, "Finding Points Within
    a Distance of a Latitude/Longitude Using Bounding Coordinates".
    """
    r = distance_km / EARTH_RADIUS_KM  # angular radius
    lat_r, lon_r = math.radians(lat), math.radians(lon)
    min_lat, max_lat = lat_r - r, lat_r + r

    # logger.info("Max Latitude", str(max_lat), "Min Latitude", str(min_lat))
    logger.info("Max Latitude: %.5f Min Latitude %.5f", math.degrees(max_lat), math.degrees(min_lat))
    if min_lat <= -math.pi / 2 or max_lat >= math.pi / 2:
        # Circle covers a pole: every longitude can be inside.
        return (
            max(MIN_LATITUDE, math.degrees(min_lat)),
            min(MAX_LATITUDE, math.degrees(max_lat)),
            [(MIN_LONGITUDE, MAX_LONGITUDE)],
        )

    # Widest longitude extent of the circle (wider than r / cos(lat) away from the equator).
    d_lon = math.asin(min(1.0, math.sin(r) / math.cos(lat_r)))
    min_lon, max_lon = math.degrees(lon_r - d_lon), math.degrees(lon_r + d_lon)
    logger.info("Max Longitude: %.5f Min Longitude %.5f", max_lon, min_lon)

    if min_lon < MIN_LONGITUDE:
        ranges = [(min_lon + 360, MAX_LONGITUDE), (MIN_LONGITUDE, max_lon)]
    elif max_lon > MAX_LONGITUDE:
        ranges = [(min_lon, MAX_LONGITUDE), (MIN_LONGITUDE, max_lon - 360)]
    else:
        ranges = [(min_lon, max_lon)]
    return math.degrees(min_lat), math.degrees(max_lat), ranges
