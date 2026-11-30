from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from fleetline import __version__, cache, routing, store

app = FastAPI(title="Fleetline API", version=__version__)
_store = store.from_env()
_cache = cache.from_env()


class NewShipment(BaseModel):
    origin: str = Field(min_length=2)
    destination: str = Field(min_length=2)
    weight_kg: float = Field(gt=0, le=30_000)


class Event(BaseModel):
    status: str


class RouteRequest(BaseModel):
    depot: tuple[float, float]
    stops: list[tuple[float, float]] = Field(max_length=200)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": __version__}


@app.post("/shipments", status_code=201)
def create_shipment(body: NewShipment) -> dict:
    return _store.create(body.origin, body.destination, body.weight_kg).to_dict()


@app.get("/shipments/{shipment_id}")
def get_shipment(shipment_id: str) -> dict:
    key = f"shipment:{shipment_id}"
    cached = _cache.get(key)
    if cached:
        return cached
    s = _store.get(shipment_id)
    if s is None:
        raise HTTPException(status_code=404, detail="shipment not found")
    data = s.to_dict()
    _cache.set(key, data)
    return data


@app.post("/shipments/{shipment_id}/events")
def add_event(shipment_id: str, body: Event) -> dict:
    if body.status not in store.STATUSES:
        raise HTTPException(status_code=422, detail=f"unknown status {body.status}")
    try:
        s = _store.advance(shipment_id, body.status)
    except store.InvalidTransition as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if s is None:
        raise HTTPException(status_code=404, detail="shipment not found")
    _cache.drop(f"shipment:{shipment_id}")
    return s.to_dict()


@app.post("/routes/optimize")
def optimize(body: RouteRequest) -> dict:
    route = routing.plan(body.depot, body.stops)
    return {"order": list(route.order), "km": round(route.km, 3), "exact": route.exact}
