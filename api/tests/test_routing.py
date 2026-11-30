import random

import pytest

from fleetline import routing

DEPOT = (40.7357, -74.1724)  # Newark hub


def _stops(seed: int, n: int) -> list[tuple[float, float]]:
    rng = random.Random(seed)
    return [(40.55 + rng.random() * 0.4, -74.25 + rng.random() * 0.55) for _ in range(n)]


def test_haversine_known_distance():
    jfk = (40.6413, -73.7781)
    lax = (33.9416, -118.4085)
    assert routing.haversine_km(jfk, lax) == pytest.approx(3983, rel=0.01)


def test_empty_route():
    route = routing.plan(DEPOT, [])
    assert route.order == () and route.km == 0


def test_single_stop_is_out_and_back():
    stop = (40.7128, -74.0060)
    route = routing.plan(DEPOT, [stop])
    assert route.order == (0,)
    assert route.km == pytest.approx(2 * routing.haversine_km(DEPOT, stop))


def test_large_routes_use_heuristic():
    route = routing.plan(DEPOT, _stops(99, 40))
    assert not route.exact
    assert sorted(route.order) == list(range(40))


# Regression suite for the exact solver. Each case is a real-world-sized route
# (10 stops) that dispatch reported as "suboptimal" at some point. The exact
# answer must never be longer than nearest-neighbour, and must visit every stop.
@pytest.mark.parametrize("seed", range(1, 37))
def test_exact_beats_or_ties_heuristic(seed):
    stops = _stops(seed, routing.EXACT_LIMIT)
    best = routing.exact(DEPOT, stops)
    greedy = routing.nearest_neighbour(DEPOT, stops)
    assert best.exact
    assert sorted(best.order) == list(range(len(stops)))
    assert best.km <= greedy.km + 1e-9
