"""Verificarea histerezisului pentru modelul VDR."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sada.config import load_config
from sada.p1.nasch import RingRoad
from sada.plotting import savefig, setup_style


def measure_flow(density, initial_state, model, seed):
    road = RingRoad(
        length=1000,
        density=density,
        vmax=model["vmax"],
        p=model["p"],
        p0=model["p0"],
        rule="vdr",
        rng=np.random.default_rng(seed)
    )

    # Configurarea starii initiale
    if initial_state == "uniform":
        road.pos = np.linspace(
            0, road.L, road.n,
            endpoint=False, dtype=int
        )
        road.vel = np.minimum(
            road.vmax, road.gaps()
        )

    elif initial_state == "jammed":
        road.pos = np.arange(road.n)
        road.vel = np.zeros(road.n, dtype=int)

    # Perioada de incalzire
    for _ in range(500):
        road.step()

    # Masurarea fluxului
    flows = []

    for _ in range(1000):
        road.step()
        flows.append(road.flow)

    return np.mean(flows) * 3600 / model["dt_s"]


def main():
    cfg = load_config("config/default.yaml")
    model = cfg["model"]
    base_seed = cfg["experiment"]["base_seed"]

    densities = np.linspace(0.05, 0.6, 12)
    repetitions = 20

    rows = []

    for density in densities:
        for state in ("uniform", "jammed"):

            flows = [
                measure_flow(
                    density, state, model, base_seed + i
                )
                for i in range(repetitions)
            ]

            rows.append({
                "density_veh_km":
                    density * 1000 / model["cell_m"],
                "initial_state": state,
                "flow_mean": np.mean(flows),
                "flow_std": np.std(flows, ddof=1)
            })

    df = pd.DataFrame(rows)
    df.to_csv("results/vdr_hysteresis.csv", index=False)

    setup_style()
    fig, ax = plt.subplots()

    for state, label in [
        ("uniform", "Distribuție uniformă"),
        ("jammed", "Coloană inițială")
    ]:
        data = df[df["initial_state"] == state]

        ax.plot(
            data["density_veh_km"],
            data["flow_mean"],
            "o-",
            label=label
        )

        ax.fill_between(
            data["density_veh_km"],
            data["flow_mean"] - data["flow_std"],
            data["flow_mean"] + data["flow_std"],
            alpha=0.15
        )

    ax.set_xlabel("Densitate [veh/km/bandă]")
    ax.set_ylabel("Flux [veh/h/bandă]")
    ax.set_title("Histerezis VDR")
    ax.legend()

    savefig(fig, "results/figures/vdr_hysteresis")

    print("Experiment VDR finalizat.")
    print("Rezultate: results/vdr_hysteresis.csv")
    print("Grafic: results/figures/vdr_hysteresis")


if __name__ == "__main__":
    main()