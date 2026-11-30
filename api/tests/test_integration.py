"""Integration tests against real Postgres and Redis. Skipped unless the env vars are set."""

import os

import pytest

from fleetline import cache, store

needs_pg = pytest.mark.skipif(not os.environ.get("DATABASE_URL"), reason="DATABASE_URL not set")
needs_redis = pytest.mark.skipif(not os.environ.get("REDIS_URL"), reason="REDIS_URL not set")


@needs_pg
def test_postgres_round_trip():
    s = store.PostgresStore(os.environ["DATABASE_URL"])
    created = s.create("Newark, NJ", "Queens, NY", 3.2)
    s.advance(created.id, "picked_up")
    loaded = s.get(created.id)
    assert loaded is not None
    assert loaded.status == "picked_up"
    assert len(loaded.history) == 2


@needs_pg
def test_postgres_rejects_bad_transition():
    s = store.PostgresStore(os.environ["DATABASE_URL"])
    created = s.create("Newark, NJ", "Bronx, NY", 1.0)
    with pytest.raises(store.InvalidTransition):
        s.advance(created.id, "delivered")


@needs_redis
def test_redis_cache_round_trip():
    c = cache.RedisCache(os.environ["REDIS_URL"])
    c.set("shipment:test", {"id": "test", "status": "created"}, ttl=5)
    assert c.get("shipment:test") == {"id": "test", "status": "created"}
    c.drop("shipment:test")
    assert c.get("shipment:test") is None
