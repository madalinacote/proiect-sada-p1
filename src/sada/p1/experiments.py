
"""Experimentele principale pentru proiectul P1."""

from __future__ import annotations

import numpy as np

from sada.p1.corridor import Corridor
from sada.p1.controller import TrafficController
from sada.mapek import FixedController


def run_one(scenario: dict, variant: dict, rng, seed: int) -> dict:

    cfg = scenario["_cfg"]
    model = cfg["model"]

    dt = float(model["dt_s"])
    warmup_s = float(model["warmup_s"])
    duration_s = float(model["duration_s"])

    total_steps = int(round(duration_s / dt))
    warmup_steps = int(round(warmup_s / dt))

    window_s = float(cfg["controller"]["window_s"])
    window_steps = max(1, int(round(window_s / dt)))

    # 1. Initializarea coridorului
    corridor = Corridor(
        cfg,
        scenario["inflow_veh_h"],
        rng,
    )

    # 2. Selectarea controllerului
    adaptive = variant["controller"] == "adaptive"

    if adaptive:
        ctrl = TrafficController(cfg["controller"])
    else:
        for segment in range(corridor.n_segments):
            corridor.set_rule(segment, variant["rule"])

        ctrl = FixedController()

    # 3. Configurarea incidentului
    incident = scenario.get("incident")

    incident_segment = None
    incident_cell = None
    incident_start = None
    incident_end = None

    if incident:
        incident_cell = int(
            incident["position_m"] / corridor.cell_m
        )

        incident_segment = (
            incident_cell // corridor.segment_cells
        )

        incident_start = float(incident["start_s"])

        incident_end = (
            incident_start
            + float(incident["duration_s"])
        )

    # 4. Initializarea masuratorilor
    exit_start = 0
    travel_start = 0

    speed_samples = []
    speed_history = []

    # 5. Rularea simularii
    for step in range(total_steps):

        t = step * dt

        # Retinem contoarele la sfarsitul incalzirii
        if step == warmup_steps:
            exit_start = corridor.exit_count
            travel_start = len(corridor.travel_times)

        # Activarea si dezactivarea incidentului
        if incident:
            active = incident_start <= t < incident_end

            corridor.block(
                int(incident["lane"]),
                incident_cell,
                active,
            )

        corridor.step()

        # Colectarea masuratorilor pentru MAPE-K
        if adaptive:
            ctrl.collect(corridor)

        # Colectarea vitezei pe tronsonul afectat
        if incident:
            measurements = corridor.segment_measurements()

            speed_samples.append(
                float(
                    measurements["speed_km_h"][
                        incident_segment
                    ]
                )
            )

        # Decizie la sfarsitul fiecarei ferestre
        if (step + 1) % window_steps == 0:

            current_time = (step + 1) * dt

            if incident:
                speed_history.append(
                    (
                        current_time - window_steps * dt,
                        current_time,
                        float(np.mean(speed_samples)),
                    )
                )

                speed_samples.clear()

            ctrl.step(corridor, current_time)

    # 6. Timpul mediu de parcurs
    travel_times = corridor.travel_times[travel_start:]

    travel_time_mean = (
        float(np.mean(travel_times))
        if travel_times
        else float("nan")
    )

    # 7. Debitul la iesire dupa incalzire
    measurement_s = (total_steps - warmup_steps) * dt

    exited = corridor.exit_count - exit_start

    throughput = (
        exited * 3600.0 / measurement_s
        if measurement_s > 0
        else float("nan")
    )

    # 8. Timpul de recuperare
    recovery_time = float("nan")

    if incident:

        before = [
            speed
            for begin, end, speed in speed_history
            if begin >= warmup_s
            and end <= incident_start
        ]

        if before:

            baseline_speed = float(np.mean(before))

            threshold = 0.9 * baseline_speed

            if baseline_speed > 0:

                for begin, end, speed in speed_history:

                    if begin < max(incident_end, warmup_s):
                        continue

                    if speed >= threshold:

                        recovery_time = end - incident_end

                        break

    # 9. Rezultatele experimentului
    return {
        "travel_time_mean": travel_time_mean,
        "throughput": throughput,
        "recovery_time": recovery_time,
    }
