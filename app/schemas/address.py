from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.core.constants import (
    MAX_LATITUDE,
    MAX_LONGITUDE,
    MIN_LATITUDE,
    MIN_LONGITUDE,
    NAME_MAX_LENGTH,
)

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=NAME_MAX_LENGTH)]
Latitude = Annotated[float, Field(ge=MIN_LATITUDE, le=MAX_LATITUDE)]
Longitude = Annotated[float, Field(ge=MIN_LONGITUDE, le=MAX_LONGITUDE)]


class AddressCreate(BaseModel):
    name: Name
    latitude: Latitude
    longitude: Longitude


class AddressUpdate(BaseModel):
    """Partial update: send only the fields to change."""

    name: Name | None = None
    latitude: Latitude | None = None
    longitude: Longitude | None = None

    @model_validator(mode="after")
    def no_explicit_nulls(self) -> "AddressUpdate":
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class AddressOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    latitude: float
    longitude: float


class AddressWithDistance(AddressOut):
    distance_km: float
