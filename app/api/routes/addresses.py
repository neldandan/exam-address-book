from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response, status
from sqlalchemy.orm import Session

from app.core.constants import (
    MAX_ADDRESS_ID,
    MAX_LATITUDE,
    MAX_LONGITUDE,
    MAX_SEARCH_DISTANCE_KM,
    MIN_ADDRESS_ID,
    MIN_LATITUDE,
    MIN_LONGITUDE,
)
from app.db.session import get_db
from app.schemas.address import AddressCreate, AddressOut, AddressUpdate, AddressWithDistance
from app.services import address as service

router = APIRouter(prefix="/addresses", tags=["addresses"])
Db = Annotated[Session, Depends(get_db)]
AddressId = Annotated[int, Path(ge=MIN_ADDRESS_ID, le=MAX_ADDRESS_ID)]


@router.post("", response_model=AddressOut, status_code=status.HTTP_201_CREATED)
def create_address(data: AddressCreate, db: Db):
    return service.create(db, data)


@router.patch("/{address_id}", response_model=AddressOut)
def update_address(address_id: AddressId, data: AddressUpdate, db: Db):
    address = service.update(db, address_id, data)
    if address is None:
        raise HTTPException(status_code=404, detail="Address not found")
    return address


@router.delete("/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_address(address_id: AddressId, db: Db):
    if not service.delete(db, address_id):
        raise HTTPException(status_code=404, detail="Address not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("", response_model=list[AddressWithDistance])
def search_addresses(
    db: Db,
    lat: Annotated[float, Query(ge=MIN_LATITUDE, le=MAX_LATITUDE)],
    lon: Annotated[float, Query(ge=MIN_LONGITUDE, le=MAX_LONGITUDE)],
    distance_km: Annotated[float, Query(gt=0, le=MAX_SEARCH_DISTANCE_KM)],
):
    """Addresses within `distance_km` of (lat, lon), nearest first."""
    return service.search_nearby(db, lat, lon, distance_km)
