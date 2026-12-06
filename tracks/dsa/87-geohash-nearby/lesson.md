# Geospatial index: geohash and "drivers within radius"

**The problem in a real system.** A rider opens Uber or Lyft; the dispatcher needs the available
drivers within 2 km, now, while every driver's location changes every 4 seconds. Yelp needs
restaurants near a point; Tinder needs people within a radius. Scanning every driver and computing a
distance is O(n) per query, hopeless at millions of drivers and thousands of queries per second. A
B-tree index on `lat` alone or `lon` alone does not help much either: a narrow latitude band still spans
the whole globe in longitude.

You need **one key that preserves 2-D locality**, so nearby points share structure you can look up.

**Geohash: how it works.** Treat the world as a rectangle and binary-search it, alternating axes:

```
bit 1 (lon): is lon >= 0?      [-180, 180] -> [0, 180]       1
bit 2 (lat): is lat >= 0?      [-90, 90]   -> [0, 90]        1
bit 3 (lon): is lon >= 90?     [0, 180]    -> [0, 90]        0
...
every 5 bits -> one base32 character ("0123456789bcdefghjkmnpqrstuvwxyz")
```

Interleaving longitude and latitude bits traces a **Z-order curve**: a 1-D ordering that mostly keeps
nearby 2-D points close together. Each character narrows the cell by 32x:

| precision | cell size (roughly, mid-latitudes) |
|---|---|
| 4 | 39 km x 20 km |
| 5 | 4.9 km x 4.9 km |
| 6 | 1.2 km x 0.6 km |
| 7 | 153 m x 153 m |

**The key property.** A geohash is a prefix of the geohashes of every point inside it. So "all points in
cell `9q8yy`" is a prefix scan on a sorted store, or a single bucket lookup in a hash map keyed by the
precision-5 cell.

**The edge problem.** The converse is false: two points 20 m apart across a cell boundary can share no
prefix at all. So a radius query looks at the query's own cell **plus its 8 neighbors**. If the radius
is at most one cell's height and width, the circle cannot reach beyond those 9 cells. Then filter the
candidates by real distance (haversine), because cells are rectangles and the query is a circle.

**Neighbors.** The simple, correct approach: take the cell's center, step one cell height/width in each
direction, wrap longitude across the antimeridian (east of 180° is -180°), skip anything past a pole,
and re-encode at the same precision. (Libraries use lookup tables on the last character instead;
same answer, faster.)

| operation | cost |
|---|---|
| `encode` / `bounds` | O(precision) |
| `upsert` / `remove` | O(precision): one hash-map move per location update |
| `nearby` | O(9 cells' points) + sort of the hits; independent of the world's total |

**The alternative: a point quadtree.** Start with one square; when it holds more than `capacity` points,
split it into 4 quadrants, recursively. Density-adaptive: downtown splits deep, the desert stays one
node. Range query: descend only into quadrants that intersect the circle's bounding box. Nearest-k: a
best-first search with a heap ordered by distance to each quadrant. It wins when density varies wildly
and you need nearest-k, but it is a pointer structure in one process's memory, harder to shard and to
update millions of times a minute. Production systems mostly use cell systems (geohash, Google's S2,
Uber's hexagonal H3) for storage and sharding.

## What an interviewer would probe
1. Why not an index on latitude and another on longitude? (Each alone selects a thin band around the
   whole planet; intersecting two big result sets is expensive.)
2. Why do you need the 8 neighbors? (The predict question.)
3. How do you pick the precision for a given radius? What if the radius is much bigger than a cell?
   (Pick the finest precision whose cell is at least the radius; or cover the circle with more cells.)
4. Drivers move every few seconds. What does an update cost, and how do you shard? (O(1) cell move;
   shard by geohash prefix, so a city lives on a few shards, with hot cities split further.)
5. Geohash or quadtree? (Answered in the follow-up.)

## Your task (`exercise.py`)
`BASE32` and `haversine_km` are provided.
- `encode(lat, lon, precision=9) -> str`: longitude bit first; a coordinate equal to the midpoint goes to
  the upper half. `ValueError` if `lat` is outside [-90, 90] or `lon` outside [-180, 180].
- `bounds(geohash) -> (min_lat, min_lon, max_lat, max_lon)`; `ValueError` on a character not in `BASE32`.
- `decode(geohash) -> (lat, lon)`: the cell's center.
- `neighbors(geohash) -> dict` with keys `"n", "ne", "e", "se", "s", "sw", "w", "nw"`, same precision.
  Wrap longitude across ±180°. Directions that would go past a pole are left out.
- `GeoIndex(precision=6)`:
  - `upsert(item_id, lat, lon)`: insert, or move an existing item (it must leave its old cell).
  - `remove(item_id)`: `KeyError` if unknown.
  - `nearby(lat, lon, radius_km) -> list[(distance_km, item_id)]`, sorted by distance (then id), every
    item with `haversine_km(lat, lon, item_lat, item_lon) <= radius_km`. Search only the query cell and
    its neighbors. Raise `ValueError` if `radius_km` is bigger than the cell's height or width in km
    (1° of latitude ≈ 111.2 km; 1° of longitude ≈ 111.2 · cos(latitude) km). The tests use radii well
    inside or well outside that limit.

The tests compare `nearby` with brute force over 4,000 drivers, and time 300 queries over 30,000 drivers.

## How this connects
- **Binary search (14)**: encoding is two interleaved binary searches, one bit per halving.
- **Hash map (06)**: the index is a dict from cell to the set of items in it; the geohash is just a
  locality-preserving hash.
- **Trie (09)**: geohash prefixes form a 32-ary trie; a quadtree is the 4-ary, adaptive version.
- **Top-k / heaps (32, 33)**: "the 5 nearest drivers" is the nearby query followed by a size-k heap on
  distance, or best-first search over quadtree cells.
- **Consistent hashing (82)**: shard the cells across servers; prefix-based sharding keeps a city on
  few machines but needs splitting for hot spots.
- **Rate limiter (python/21)** and **LRU cache (12)**: a dispatch service caches "drivers per cell"
  and throttles location updates per driver; both are keyed by the same ids this index stores.
