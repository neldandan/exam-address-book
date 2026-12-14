import math

import pytest

from geopy.distance import great_circle

from app.core.constants import EARTH_RADIUS_KM
from app.services.geo import bounding_box, great_circle_km


def test_great_circle_manila_cebu():
    assert great_circle_km(14.5995, 120.9842, 10.3157, 123.8854) == pytest.approx(570, abs=5)


def test_great_circle_zero():
    assert great_circle_km(10, 20, 10, 20) == 0


def test_bounding_box_contains_widest_point_of_circle():
    # Away from the equator the circle's easternmost point lies poleward of the
    # centre, where a degree of longitude is shorter. The box must include it.
    lat, lon, d = 60.0, 10.0, 1000.0
    r = d / EARTH_RADIUS_KM
    t_lat = math.degrees(math.asin(math.sin(math.radians(lat)) / math.cos(r)))
    t_lon = lon + math.degrees(math.asin(math.sin(r) / math.cos(math.radians(lat))))
    assert great_circle_km(lat, lon, t_lat, t_lon) == pytest.approx(d, abs=0.01)

    min_lat, max_lat, [(lo, hi)] = bounding_box(lat, lon, d)
    assert min_lat <= t_lat <= max_lat
    assert lo <= t_lon <= hi + 1e-9
    # The simpler d / (111 km * cos(lat)) width would miss it.
    assert t_lon > lon + d / (EARTH_RADIUS_KM * math.radians(1) * math.cos(math.radians(lat)))


def _inside(box, lat, lon):
    min_lat, max_lat, ranges = box
    return min_lat <= lat <= max_lat and any(lo <= lon <= hi for lo, hi in ranges)


@pytest.mark.parametrize("lat", [0.0, 30.0, 60.0, 75.0, -60.0])
def test_bounding_box_contains_circle(lat):
    # Every point exactly `d` km away in any direction must be inside the box.
    lon, d = 10.0, 1000.0
    box = bounding_box(lat, lon, d)
    for bearing in range(0, 360, 5):
        p = great_circle(kilometers=d, radius=EARTH_RADIUS_KM).destination((lat, lon), bearing)
        assert _inside(box, p.latitude, p.longitude), bearing
