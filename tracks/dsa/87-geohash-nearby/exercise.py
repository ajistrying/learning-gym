import math

BASE32 = "0123456789bcdefghjkmnpqrstuvwxyz"  # geohash alphabet: no a, i, l, o


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in km."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(a))


def encode(lat: float, lon: float, precision: int = 9) -> str:
    raise NotImplementedError


def bounds(geohash: str) -> tuple[float, float, float, float]:
    """(min_lat, min_lon, max_lat, max_lon) of the cell."""
    raise NotImplementedError


def decode(geohash: str) -> tuple[float, float]:
    """Center (lat, lon) of the cell."""
    raise NotImplementedError


def neighbors(geohash: str) -> dict[str, str]:
    raise NotImplementedError


class GeoIndex:
    def __init__(self, precision: int = 6):
        raise NotImplementedError

    def upsert(self, item_id: str, lat: float, lon: float) -> None:
        raise NotImplementedError

    def remove(self, item_id: str) -> None:
        raise NotImplementedError

    def nearby(self, lat: float, lon: float, radius_km: float) -> list[tuple[float, str]]:
        raise NotImplementedError
