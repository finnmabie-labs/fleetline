"""Shipment storage. In-memory by default, Postgres when DATABASE_URL is set."""

from __future__ import annotations

import json
import os
import threading
import uuid
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime

STATUSES = ("created", "picked_up", "in_transit", "delivered")
ALLOWED = {
    "created": {"picked_up"},
    "picked_up": {"in_transit"},
    "in_transit": {"in_transit", "delivered"},
    "delivered": set(),
}


class InvalidTransition(ValueError):
    pass


@dataclass
class Shipment:
    id: str
    origin: str
    destination: str
    weight_kg: float
    status: str = "created"
    history: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _now() -> str:
    return datetime.now(UTC).isoformat()


class MemoryStore:
    def __init__(self) -> None:
        self._items: dict[str, Shipment] = {}
        self._lock = threading.Lock()

    def create(self, origin: str, destination: str, weight_kg: float) -> Shipment:
        s = Shipment(id=uuid.uuid4().hex[:12], origin=origin, destination=destination, weight_kg=weight_kg)
        s.history.append({"status": "created", "at": _now()})
        with self._lock:
            self._items[s.id] = s
        return s

    def get(self, shipment_id: str) -> Shipment | None:
        return self._items.get(shipment_id)

    def advance(self, shipment_id: str, status: str) -> Shipment | None:
        with self._lock:
            s = self._items.get(shipment_id)
            if s is None:
                return None
            if status not in ALLOWED[s.status]:
                raise InvalidTransition(f"{s.status} -> {status} is not allowed")
            s.status = status
            s.history.append({"status": status, "at": _now()})
            return s


class PostgresStore:
    def __init__(self, url: str) -> None:
        import psycopg

        self._conn = psycopg.connect(url, autocommit=True)
        self._conn.execute(
            """
            create table if not exists shipments (
                id text primary key,
                origin text not null,
                destination text not null,
                weight_kg double precision not null,
                status text not null,
                history jsonb not null
            )
            """
        )

    def create(self, origin: str, destination: str, weight_kg: float) -> Shipment:
        s = Shipment(id=uuid.uuid4().hex[:12], origin=origin, destination=destination, weight_kg=weight_kg)
        s.history.append({"status": "created", "at": _now()})
        self._conn.execute(
            "insert into shipments values (%s, %s, %s, %s, %s, %s)",
            (s.id, s.origin, s.destination, s.weight_kg, s.status, json.dumps(s.history)),
        )
        return s

    def get(self, shipment_id: str) -> Shipment | None:
        row = self._conn.execute(
            "select id, origin, destination, weight_kg, status, history from shipments where id = %s",
            (shipment_id,),
        ).fetchone()
        if row is None:
            return None
        return Shipment(*row[:5], history=list(row[5]))

    def advance(self, shipment_id: str, status: str) -> Shipment | None:
        s = self.get(shipment_id)
        if s is None:
            return None
        if status not in ALLOWED[s.status]:
            raise InvalidTransition(f"{s.status} -> {status} is not allowed")
        s.status = status
        s.history.append({"status": status, "at": _now()})
        self._conn.execute(
            "update shipments set status = %s, history = %s where id = %s",
            (s.status, json.dumps(s.history), s.id),
        )
        return s


def from_env():
    url = os.environ.get("DATABASE_URL")
    return PostgresStore(url) if url else MemoryStore()
