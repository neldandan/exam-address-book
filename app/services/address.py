from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.models.address import Address
from app.schemas.address import AddressCreate, AddressUpdate, AddressWithDistance
from app.services.geo import bounding_box, great_circle_km

logger = get_logger(__name__)


def create(db: Session, data: AddressCreate) -> Address:
    address = Address(**data.model_dump())
    db.add(address)
    db.commit()
    db.refresh(address)
    return address


def update(db: Session, address_id: int, data: AddressUpdate) -> Address | None:
    address = db.get(Address, address_id)
    if address is None:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(address, field, value)
    db.commit()
    db.refresh(address)
    return address


def delete(db: Session, address_id: int) -> bool:
    address = db.get(Address, address_id)
    if address is None:
        return False
    db.delete(address)
    db.commit()
    return True


def search_nearby(db: Session, lat: float, lon: float, distance_km: float) -> list[AddressWithDistance]:
    # Prefilter in SQL with a bounding box (can use the lat/lon index).
    min_lat, max_lat, lon_ranges = bounding_box(lat, lon, distance_km)
    stmt = select(Address).where(
        Address.latitude.between(min_lat, max_lat),
        or_(*(and_(Address.longitude >= lo, Address.longitude <= hi) for lo, hi in lon_ranges)),
    )

    # Exact filter with great-circle distance: drops the box corners outside the circle.
    results = []
    candidates = db.scalars(stmt).all()
    for a in candidates:
        d = great_circle_km(lat, lon, a.latitude, a.longitude)
        if d <= distance_km:
            results.append(
                AddressWithDistance(
                    id=a.id, name=a.name, latitude=a.latitude, longitude=a.longitude, distance_km=round(d, 3)
                )
            )
    logger.info(
        "geo search lat=%s lon=%s distance_km=%s: retrieved=%d filtered=%d",
        lat,
        lon,
        distance_km,
        len(candidates),
        len(results),
    )
    return sorted(results, key=lambda r: r.distance_km)
