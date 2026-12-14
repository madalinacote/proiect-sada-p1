
"""Controllerul MAPE-K pentru coridorul urban."""

from __future__ import annotations

import numpy as np

from sada.mapek import Controller


REGIMES = ("liber", "aglomerat", "blocat")


class TrafficController(Controller):
    """Controller adaptiv pentru tronsoanele coridorului."""

    RULE_BY_REGIME = {
        "liber": "nasch",
        "aglomerat": "vdr",
        "blocat": "sts",
    }

    # M - Monitorizare
    def monitor(self, corridor, t):

        measurements = corridor.segment_measurements()

        return {
            "density_veh_km": np.asarray(
                measurements["density_veh_km"],
                dtype=float
            ).tolist(),

            "speed_km_h": np.asarray(
                measurements["speed_km_h"],
                dtype=float
            ).tolist(),

            "current_rules": list(corridor.segment_rule),
        }

    # A - Analiza regimului de trafic
    def analyze(self, measurements, t):

        cfg = self.k.config

        enter_dense = float(cfg["enter_dense"])
        exit_dense = float(cfg["exit_dense"])
        enter_jam = float(cfg["enter_jam"])
        exit_jam = float(cfg["exit_jam"])

        densities = measurements["density_veh_km"]

        previous_regimes = self.k.state.get(
            "regimes",
            ["liber"] * len(densities)
        )

        regimes = []

        for segment, density in enumerate(densities):

            previous = previous_regimes[segment]

            # Intrare sau mentinere in regimul blocat
            if density >= enter_jam:
                regime = "blocat"

            elif previous == "blocat" and density >= exit_jam:
                regime = "blocat"

            # Intrare sau mentinere in regimul aglomerat
            elif density >= enter_dense:
                regime = "aglomerat"

            elif (
                previous in ("aglomerat", "blocat")
                and density >= exit_dense
            ):
                regime = "aglomerat"

            else:
                regime = "liber"

            regimes.append(regime)

        self.k.state["regimes"] = regimes.copy()

        return {
            "regimes": regimes,
            "current_rules": measurements["current_rules"],
        }

    # P - Planificarea schimbarilor
    def plan(self, assessment, t):

        regimes = assessment["regimes"]
        current_rules = assessment["current_rules"]

        actions = []

        for segment, regime in enumerate(regimes):

            new_rule = self.RULE_BY_REGIME[regime]
            old_rule = current_rules[segment]

            if new_rule != old_rule:

                actions.append({
                    "segment": segment,
                    "regime": regime,
                    "old_rule": old_rule,
                    "new_rule": new_rule,
                })

        if not actions:
            return None

        return actions

    # E - Executarea schimbarilor
    def execute(self, corridor, action, t):

        for change in action:

            segment = change["segment"]
            new_rule = change["new_rule"]

            corridor.set_rule(segment, new_rule)

        self.k.state["current_rules"] = list(
            corridor.segment_rule
        )
