import random
import signal
from contextlib import contextmanager

import pytest

from exercise import GeoIndex, bounds, decode, encode, haversine_km, neighbors

SF = (37.7749, -122.4194)


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: does nearby only look at 9 cells?")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def scatter(rng, n, half_deg=0.05):
    return {f"driver{i}": (SF[0] + rng.uniform(-half_deg, half_deg), SF[1] + rng.uniform(-half_deg, half_deg))
            for i in range(n)}


def test_encode_known_values():
    assert encode(42.6, -5.6, 5) == "ezs42"
    assert encode(57.64911, 10.40744, 11) == "u4pruydqqvj"
    assert len(encode(*SF)) == 9


def test_encode_rejects_bad_input():
    for lat, lon in [(91, 0), (-91, 0), (0, 181), (0, -181)]:
        with pytest.raises(ValueError):
            encode(lat, lon)


def test_prefix_means_containment():
    rng = random.Random(3)
    for _ in range(200):
        lat, lon = rng.uniform(-89, 89), rng.uniform(-179, 179)
        full = encode(lat, lon, 10)
        for p in range(1, 10):
            assert encode(lat, lon, p) == full[:p]


def test_bounds_and_decode():
    lat_lo, lon_lo, lat_hi, lon_hi = bounds("ezs42")
    assert lat_lo == pytest.approx(42.5830078125) and lat_hi == pytest.approx(42.626953125)
    assert lon_lo == pytest.approx(-5.625) and lon_hi == pytest.approx(-5.5810546875)
    assert decode("ezs42") == pytest.approx((42.60498046875, -5.60302734375))
    with pytest.raises(ValueError):
        bounds("ezsa2")  # 'a' is not in the alphabet


def test_round_trip_stays_inside_the_cell():
    rng = random.Random(5)
    for _ in range(300):
        lat, lon = rng.uniform(-90, 90), rng.uniform(-180, 180)
        gh = encode(lat, lon, 7)
        lat_lo, lon_lo, lat_hi, lon_hi = bounds(gh)
        assert lat_lo <= lat <= lat_hi and lon_lo <= lon <= lon_hi
        clat, clon = decode(gh)
        assert encode(clat, clon, 7) == gh


def test_neighbors_known_cell():
    assert neighbors("gbsuv") == {"n": "gbsvj", "ne": "gbsvn", "e": "gbsuy", "se": "gbsuw",
                                  "s": "gbsut", "sw": "gbsus", "w": "gbsuu", "nw": "gbsvh"}


def test_neighbors_share_an_edge():
    rng = random.Random(8)
    for _ in range(100):
        gh = encode(rng.uniform(-80, 80), rng.uniform(-170, 170), rng.randint(2, 8))
        lat_lo, lon_lo, lat_hi, lon_hi = bounds(gh)
        n, e = bounds(neighbors(gh)["n"]), bounds(neighbors(gh)["e"])
        assert n[0] == pytest.approx(lat_hi) and n[1] == pytest.approx(lon_lo)
        assert e[1] == pytest.approx(lon_hi) and e[0] == pytest.approx(lat_lo)
        assert len(set(neighbors(gh).values()) | {gh}) == 9


def test_neighbors_wrap_the_antimeridian_and_stop_at_poles():
    assert neighbors("xbpbpbpb")["e"] == "80000000"
    assert neighbors("80000000")["w"] == "xbpbpbpb"
    north_edge = neighbors("zzzz")
    assert set(north_edge) == {"e", "se", "s", "sw", "w"}


def test_nearby_matches_brute_force():
    rng = random.Random(87)
    drivers = scatter(rng, 4000)
    index = GeoIndex(precision=5)
    for d, (lat, lon) in drivers.items():
        index.upsert(d, lat, lon)
    for _ in range(40):
        qlat, qlon = SF[0] + rng.uniform(-0.04, 0.04), SF[1] + rng.uniform(-0.04, 0.04)
        radius = rng.uniform(0.3, 3.5)
        got = index.nearby(qlat, qlon, radius)
        want = sorted((haversine_km(qlat, qlon, lat, lon), d) for d, (lat, lon) in drivers.items()
                      if haversine_km(qlat, qlon, lat, lon) <= radius)
        assert [d for _, d in got] == [d for _, d in want]
        assert [dist for dist, _ in got] == pytest.approx([dist for dist, _ in want])


def test_upsert_moves_and_remove():
    index = GeoIndex(precision=6)
    index.upsert("car", *SF)
    assert [d for _, d in index.nearby(*SF, 0.5)] == ["car"]
    index.upsert("car", 40.7128, -74.0060)  # drove to New York
    assert index.nearby(*SF, 0.5) == []
    assert [d for _, d in index.nearby(40.7128, -74.0060, 0.5)] == ["car"]
    index.remove("car")
    assert index.nearby(40.7128, -74.0060, 0.5) == []
    with pytest.raises(KeyError):
        index.remove("car")


def test_radius_larger_than_a_cell_is_refused():
    index = GeoIndex(precision=6)  # cells ~0.6 km tall
    with pytest.raises(ValueError):
        index.nearby(*SF, 5)


def test_nearby_only_scans_nearby_cells():
    rng = random.Random(1)
    index = GeoIndex(precision=6)
    for d, (lat, lon) in scatter(rng, 30_000).items():
        index.upsert(d, lat, lon)
    queries = [(SF[0] + rng.uniform(-0.04, 0.04), SF[1] + rng.uniform(-0.04, 0.04)) for _ in range(300)]
    with time_limit(1.5):
        found = sum(len(index.nearby(lat, lon, 0.5)) for lat, lon in queries)
    assert found > 0
