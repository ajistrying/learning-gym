import math

BASE32 = "0123456789bcdefghjkmnpqrstuvwxyz"  # geohash alphabet: no a, i, l, o
KM_PER_DEG_LAT = 111.2


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in km."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(a))


def encode(lat: float, lon: float, precision: int = 9) -> str:
    if not (-90 <= lat <= 90 and -180 <= lon <= 180) or precision < 1:
        raise ValueError("lat in [-90, 90], lon in [-180, 180], precision >= 1")
    lat_lo, lat_hi, lon_lo, lon_hi = -90.0, 90.0, -180.0, 180.0
    out, bits, ch, even = [], 0, 0, True  # even bit -> longitude
    while len(out) < precision:
        if even:
            mid = (lon_lo + lon_hi) / 2
            if lon >= mid:
                ch, lon_lo = ch * 2 + 1, mid
            else:
                ch, lon_hi = ch * 2, mid
        else:
            mid = (lat_lo + lat_hi) / 2
            if lat >= mid:
                ch, lat_lo = ch * 2 + 1, mid
            else:
                ch, lat_hi = ch * 2, mid
        even, bits = not even, bits + 1
        if bits == 5:
            out.append(BASE32[ch])
            bits, ch = 0, 0
    return "".join(out)


def bounds(geohash: str) -> tuple[float, float, float, float]:
    """(min_lat, min_lon, max_lat, max_lon) of the cell."""
    lat_lo, lat_hi, lon_lo, lon_hi = -90.0, 90.0, -180.0, 180.0
    even = True
    for c in geohash:
        v = BASE32.find(c)
        if v < 0:
            raise ValueError(f"invalid geohash character {c!r}")
        for shift in range(4, -1, -1):
            bit = (v >> shift) & 1
            if even:
                mid = (lon_lo + lon_hi) / 2
                lon_lo, lon_hi = (mid, lon_hi) if bit else (lon_lo, mid)
            else:
                mid = (lat_lo + lat_hi) / 2
                lat_lo, lat_hi = (mid, lat_hi) if bit else (lat_lo, mid)
            even = not even
    return lat_lo, lon_lo, lat_hi, lon_hi


def decode(geohash: str) -> tuple[float, float]:
    """Center (lat, lon) of the cell."""
    lat_lo, lon_lo, lat_hi, lon_hi = bounds(geohash)
    return (lat_lo + lat_hi) / 2, (lon_lo + lon_hi) / 2


def neighbors(geohash: str) -> dict[str, str]:
    lat_lo, lon_lo, lat_hi, lon_hi = bounds(geohash)
    lat, lon = (lat_lo + lat_hi) / 2, (lon_lo + lon_hi) / 2
    dlat, dlon = lat_hi - lat_lo, lon_hi - lon_lo
    out = {}
    for name, dy, dx in [("n", 1, 0), ("ne", 1, 1), ("e", 0, 1), ("se", -1, 1),
                         ("s", -1, 0), ("sw", -1, -1), ("w", 0, -1), ("nw", 1, -1)]:
        nlat = lat + dy * dlat
        if not -90 < nlat < 90:
            continue  # past a pole: no cell there
        nlon = (lon + dx * dlon + 180) % 360 - 180  # wrap across the antimeridian
        out[name] = encode(nlat, nlon, len(geohash))
    return out


class GeoIndex:
    def __init__(self, precision: int = 6):
        self.precision = precision
        self.cells = {}  # geohash -> set of ids
        self.points = {}  # id -> (lat, lon, geohash)

    def upsert(self, item_id: str, lat: float, lon: float) -> None:
        if item_id in self.points:
            self.remove(item_id)
        cell = encode(lat, lon, self.precision)
        self.points[item_id] = (lat, lon, cell)
        self.cells.setdefault(cell, set()).add(item_id)

    def remove(self, item_id: str) -> None:
        _, _, cell = self.points.pop(item_id)
        ids = self.cells[cell]
        ids.discard(item_id)
        if not ids:
            del self.cells[cell]

    def nearby(self, lat: float, lon: float, radius_km: float) -> list[tuple[float, str]]:
        center = encode(lat, lon, self.precision)
        lat_lo, lon_lo, lat_hi, lon_hi = bounds(center)
        height_km = (lat_hi - lat_lo) * KM_PER_DEG_LAT
        # Narrowest width any of the 9 cells can have: at the poleward edge of the outer row.
        poleward = min(90.0, max(abs(lat_lo), abs(lat_hi)) + (lat_hi - lat_lo))
        width_km = (lon_hi - lon_lo) * KM_PER_DEG_LAT * math.cos(math.radians(poleward))
        if radius_km > min(height_km, width_km):
            raise ValueError("radius larger than one cell: use a coarser precision")
        out = []
        for cell in [center, *neighbors(center).values()]:
            for item_id in self.cells.get(cell, ()):
                plat, plon, _ = self.points[item_id]
                d = haversine_km(lat, lon, plat, plon)
                if d <= radius_km:
                    out.append((d, item_id))
        out.sort()
        return out
