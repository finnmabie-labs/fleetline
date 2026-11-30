"""Delivery route planning.

Small routes are solved exactly (brute force over every visiting order), which is
what dispatchers asked for: they want the provably shortest route when a driver
has a handful of stops. Larger routes fall back to nearest-neighbour.
"""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass

EARTH_RADIUS_KM = 6371.0088
EXACT_LIMIT = 10  # stops; above this we use the heuristic

Point = tuple[float, float]


def haversine_km(a: Point, b: Point) -> float:
    lat1, lon1 = map(math.radians, a)
    lat2, lon2 = map(math.radians, b)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(h))


@dataclass(frozen=True)
class Route:
    order: tuple[int, ...]
    km: float
    exact: bool


def _distance_matrix(points: list[Point]) -> list[list[float]]:
    return [[haversine_km(p, q) for q in points] for p in points]


def _length(dist: list[list[float]], order: tuple[int, ...]) -> float:
    """Length of depot -> stops in `order` -> depot. Index 0 is the depot."""
    total = dist[0][order[0]]
    for i in range(len(order) - 1):
        total += dist[order[i]][order[i + 1]]
    return total + dist[order[-1]][0]


def nearest_neighbour(depot: Point, stops: list[Point]) -> Route:
    if not stops:
        return Route(order=(), km=0.0, exact=True)
    points = [depot, *stops]
    dist = _distance_matrix(points)
    remaining = set(range(1, len(points)))
    current = 0
    order: list[int] = []
    while remaining:
        nxt = min(remaining, key=lambda j: dist[current][j])
        order.append(nxt)
        remaining.remove(nxt)
        current = nxt
    order_t = tuple(order)
    return Route(order=tuple(i - 1 for i in order_t), km=_length(dist, order_t), exact=False)


def exact(depot: Point, stops: list[Point]) -> Route:
    if not stops:
        return Route(order=(), km=0.0, exact=True)
    points = [depot, *stops]
    dist = _distance_matrix(points)
    best_order: tuple[int, ...] | None = None
    best_km = math.inf
    for perm in itertools.permutations(range(1, len(points))):
        km = _length(dist, perm)
        if km < best_km:
            best_km = km
            best_order = perm
    assert best_order is not None
    return Route(order=tuple(i - 1 for i in best_order), km=best_km, exact=True)


def plan(depot: Point, stops: list[Point]) -> Route:
    if len(stops) <= EXACT_LIMIT:
        return exact(depot, stops)
    return nearest_neighbour(depot, stops)
