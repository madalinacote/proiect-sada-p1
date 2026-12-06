"""Coridorul urban: 2-3 benzi, intrare și ieșire deschise, tronsoane de măsurare.

TODO (GHID.md, pasul 5). Structura de mai jos e o sugestie; o puteți schimba.

Ce trebuie să știe să facă:
  - să injecteze vehicule la intrare după un debit [veh/h] (proces Poisson pe pas);
  - să aplice regula curentă *a fiecărui tronson* (regula poate diferi pe tronsoane);
  - să schimbe banda după o regulă simplă (blocat în față, loc pe banda vecină);
  - să scoată vehiculele la ieșire și să le rețină timpul de parcurs;
  - să blocheze temporar o celulă pe o bandă (incidentul);
  - să întoarcă măsurători pe tronsoane (densitate, viteză medie) pentru controller.
"""

from __future__ import annotations

import numpy as np


class Corridor:
    def __init__(self, cfg: dict, inflow_veh_h: float,
                 rng: np.random.Generator):

        m = cfg["model"]
        self.rng = rng
        self.lanes = int(m["lanes"])
        self.cell_m = float(m["cell_m"])

        self.cells = int(round(m["length_m"] / self.cell_m))
        self.segment_cells = int(round(m["segment_m"] / self.cell_m))
        self.n_segments = int(np.ceil(self.cells / self.segment_cells))

        self.vmax = int(m["vmax"])
        self.p = float(m["p"])
        self.p0 = float(m["p0"])
        self.dt = float(m["dt_s"])

        self.inflow_per_step = inflow_veh_h / 3600.0 * self.dt

        self.segment_rule = ["nasch"] * self.n_segments

        self.t = 0
        self.travel_times: list[float] = []
        self.exit_count = 0

        # Matricea vitezelor: -1 = celula libera
        self.road = np.full(
            (self.lanes, self.cells), -1, dtype=int
        )

        # Momentul intrarii fiecarui vehicul
        self.entry_times = np.full(
            (self.lanes, self.cells), -1.0
        )

        # Vehicule blocate la pasul anterior (STS)
        self.blocked_before = np.zeros(
            (self.lanes, self.cells), dtype=bool
        )

        # Celule blocate de incidente
        self.blocked_cells = np.zeros(
            (self.lanes, self.cells), dtype=bool
        )

        # Coada de asteptare la intrare
        self.entry_queue = 0
        self.entered_count = 0
        self.arrival_count = 0

    def set_rule(self, segment: int, rule: str) -> None:
        if rule not in ("nasch", "vdr", "sts"):
            raise ValueError(f"Regula necunoscuta: {rule}")

        self.segment_rule[segment] = rule

    def block(self, lane: int, cell: int, active: bool) -> None:
        """Activeaza sau dezactiveaza un incident."""
        self.blocked_cells[lane, cell] = active

    def _inject_vehicles(self) -> None:
        """Introduce vehicule la inceputul coridorului."""

        arrivals = int(self.rng.poisson(self.inflow_per_step))

        self.entry_queue += arrivals
        self.arrival_count += arrivals

        for lane in self.rng.permutation(self.lanes):

            if self.entry_queue == 0:
                break

            if (
                self.road[lane, 0] == -1
                and not self.blocked_cells[lane, 0]
            ):
                self.road[lane, 0] = 0
                self.entry_times[lane, 0] = self.t * self.dt
                self.blocked_before[lane, 0] = False

                self.entry_queue -= 1
                self.entered_count += 1

    def _front_gap(self, occupied, lane, cell) -> int:
        """Numarul de celule libere din fata."""

        ahead = np.flatnonzero(occupied[lane, cell + 1:])

        if ahead.size == 0:
            # Iesirea este deschisa
            return self.cells + self.vmax

        return int(ahead[0])

    def _back_gap(self, occupied, lane, cell) -> int:
        """Numarul de celule libere din spate."""

        behind = np.flatnonzero(occupied[lane, :cell])

        if behind.size == 0:
            return self.cells + self.vmax

        return int(cell - behind[-1] - 1)

    def _change_lanes(self) -> None:
        """Schimbarea benzilor cu actualizare paralela."""

        occupied = (self.road >= 0) | self.blocked_cells
        proposals = {}

        for lane, cell in np.argwhere(self.road >= 0):

            if self.blocked_cells[lane, cell]:
                continue

            speed = self.road[lane, cell]
            current_gap = self._front_gap(
                occupied, lane, cell
            )

            # Schimbam banda doar daca suntem limitati in fata
            if current_gap >= speed + 1:
                continue

            best_lane = None
            best_gap = current_gap

            for target_lane in (lane - 1, lane + 1):

                if not 0 <= target_lane < self.lanes:
                    continue

                if occupied[target_lane, cell]:
                    continue

                front = self._front_gap(
                    occupied, target_lane, cell
                )
                back = self._back_gap(
                    occupied, target_lane, cell
                )

                if front > best_gap and back >= self.vmax:
                    best_lane = target_lane
                    best_gap = front

            if best_lane is not None:
                target = (best_lane, cell)

                proposals.setdefault(target, []).append(
                    (lane, cell)
                )

        # Aplicam doar schimbarile fara conflicte
        for (target_lane, cell), sources in proposals.items():

            if len(sources) != 1:
                continue

            source_lane, _ = sources[0]

            self.road[target_lane, cell] = (
                self.road[source_lane, cell]
            )
            self.entry_times[target_lane, cell] = (
                self.entry_times[source_lane, cell]
            )
            self.blocked_before[target_lane, cell] = (
                self.blocked_before[source_lane, cell]
            )

            self.road[source_lane, cell] = -1
            self.entry_times[source_lane, cell] = -1
            self.blocked_before[source_lane, cell] = False

    def step(self) -> None:
        """Executa un pas complet al simularii."""

        # 1. Introducerea vehiculelor
        self._inject_vehicles()

        # 2. Schimbarea benzilor
        self._change_lanes()

        # Starea initiala pentru actualizarea paralela
        occupied = (self.road >= 0) | self.blocked_cells

        new_road = np.full_like(self.road, -1)

        new_entry_times = np.full_like(
            self.entry_times, -1.0
        )

        new_blocked = np.zeros_like(
            self.blocked_before
        )

        # 3. Calcularea deplasarii fiecarui vehicul
        for lane, cell in np.argwhere(self.road >= 0):

            old_v = self.road[lane, cell]

            segment = cell // self.segment_cells
            rule = self.segment_rule[segment]

            gap = self._front_gap(
                occupied, lane, cell
            )

            # Accelerare
            v = min(old_v + 1, self.vmax)

            # Slow-to-start
            if (
                rule == "sts"
                and self.blocked_before[lane, cell]
                and gap > 0
            ):
                v = 0

            # Franare
            v = min(v, gap)

            # Probabilitatea de incetinire
            probability = self.p

            # VDR
            if rule == "vdr" and old_v == 0:
                probability = self.p0

            # Incetinire aleatoare
            if self.rng.random() < probability:
                v = max(v - 1, 0)

            # Vehicul imobilizat de un incident
            if self.blocked_cells[lane, cell]:
                v = 0

            new_cell = cell + v

            # 4. Iesirea din coridor
            if new_cell >= self.cells:

                travel_time = (
                    (self.t + 1) * self.dt
                    - self.entry_times[lane, cell]
                )

                self.travel_times.append(float(travel_time))
                self.exit_count += 1

            else:
                new_road[lane, new_cell] = v

                new_entry_times[lane, new_cell] = (
                    self.entry_times[lane, cell]
                )

                new_blocked[lane, new_cell] = (
                    (v == 0 and gap == 0)
                    or self.blocked_cells[lane, cell]
                )

        # 5. Aplicarea simultana a noii stari
        self.road = new_road
        self.entry_times = new_entry_times
        self.blocked_before = new_blocked

        self.t += 1

    def segment_measurements(self) -> dict:
        """Calculeaza densitatea si viteza pe tronsoane."""

        density = np.zeros(self.n_segments)
        speed = np.zeros(self.n_segments)

        for segment in range(self.n_segments):

            start = segment * self.segment_cells
            end = min(start + self.segment_cells, self.cells)

            section = self.road[:, start:end]

            vehicles = section[section >= 0]

            length_km = (end - start) * self.cell_m / 1000

            # Densitate [veh/km/banda]
            density[segment] = (
                vehicles.size / (length_km * self.lanes)
            )

            # Viteza medie [km/h]
            if vehicles.size > 0:
                speed[segment] = (
                    vehicles.mean()
                    * self.cell_m / self.dt * 3.6
                )

        return {
            "density_veh_km": density,
            "speed_km_h": speed
        }