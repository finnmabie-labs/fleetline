import { statusLabel, formatKm, etaMinutes } from "./format.js";

const demo = [
  { id: "a1f3c9", destination: "Brooklyn, NY", status: "in_transit", km: 14.2 },
  { id: "b7e210", destination: "Hoboken, NJ", status: "picked_up", km: 6.8 },
  { id: "c4d8aa", destination: "Queens, NY", status: "created", km: 22.5 },
];

const tbody = document.querySelector("#shipments tbody");
for (const s of demo) {
  const row = document.createElement("tr");
  row.innerHTML = `<td>${s.id}</td><td>${s.destination}</td><td>${statusLabel(s.status)}</td><td>${formatKm(s.km)} · ${etaMinutes(s.km)} min</td>`;
  tbody.appendChild(row);
}
