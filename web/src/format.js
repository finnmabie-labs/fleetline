// Display helpers for the dispatcher dashboard.

const LABELS = {
  created: "Created",
  picked_up: "Picked up",
  in_transit: "In transit",
  delivered: "Delivered",
};

export function statusLabel(status) {
  return LABELS[status] ?? "Unknown";
}

export function formatKm(km) {
  if (!Number.isFinite(km) || km < 0) throw new RangeError("km must be a non-negative number");
  return km < 10 ? `${km.toFixed(1)} km` : `${Math.round(km)} km`;
}

export function etaMinutes(km, avgKmh = 28) {
  if (avgKmh <= 0) throw new RangeError("avgKmh must be positive");
  return Math.ceil((km / avgKmh) * 60);
}
