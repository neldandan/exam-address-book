"""Application-wide constants."""

import math

# Mean Earth radius for great-circle distance (spherical model).
EARTH_RADIUS_KM = 6371.0

# Valid coordinate ranges, in degrees.
MIN_LATITUDE, MAX_LATITUDE = -90.0, 90.0
MIN_LONGITUDE, MAX_LONGITUDE = -180.0, 180.0

# Max allowed search.
MAX_SEARCH_DISTANCE_KM = 20_000

# Address name length limit.
NAME_MAX_LENGTH = 100

# Address id range: autoincrement starts at 1; SQLite INTEGER is a signed 64-bit value.
MIN_ADDRESS_ID = 1
MAX_ADDRESS_ID = 2**63 - 1
