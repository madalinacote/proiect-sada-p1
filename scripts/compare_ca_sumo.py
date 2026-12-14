
"""Comparatia diagramelor fundamentale CA si SUMO."""

from pathlib import Path
import xml.etree.ElementTree as ET

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sumolib

from sada.config import load_config
from sada.p1.corridor import Corridor
from sada.p1.sumo_tools import (
    write_e1_detectors,
    run_sumo,
    read_e1_output,
)
from sada.plotting import savefig, setup_style


def simulate_ca(cfg, demand, seed):

    m = cfg["model"]
    rng = np.random.default_rng(seed)

    corridor = Corridor(cfg, demand, rng)

    dt = float(m["dt_s"])
    warmup = float(m["warmup_s"])
    duration = float(m["duration_s"])

    rows = []

    for step in range(int(duration / dt)):

        corridor.step()

        t = (step + 1) * dt

        if t <= warmup:
            continue

        measurements = corridor.segment_measurements()

        density = measurements["density_veh_km"]
        speed = measurements["speed_km_h"]

        for segment in range(corridor.n_segments):

            # Excludem eventualul tronson final incomplet
            start = segment * corridor.segment_cells
            end = min(
                start + corridor.segment_cells,
                corridor.cells,
            )

            if end - start < corridor.segment_cells:
                continue

            rows.append({
                "demand": demand,
                "time": t,
                "segment": segment,
                "density_veh_km": density[segment],
                "flow_veh_h": (
                    density[segment] * speed[segment]
                ),
            })

    df = pd.DataFrame(rows)

    df["window"] = (
        (df["time"] - dt) // cfg["controller"]["window_s"]
    )

    return df.groupby(
        ["demand", "segment", "window"],
        as_index=False,
    )[["density_veh_km", "flow_veh_h"]].mean()


def create_routes(cfg, demand, path):

    root = ET.Element("routes")

    m = cfg["model"]

    max_speed = (
        m["vmax"] * m["cell_m"] / m["dt_s"]
    )

    ET.SubElement(
        root,
        "vType",
        id="car",
        accel="2.6",
        decel="4.5",
        sigma="0.5",
        length="5",
        minGap="2.5",
        maxSpeed=str(max_speed),
    )

    ET.SubElement(
        root,
        "flow",
        id="traffic",
        type="car",
        begin="0",
        end=str(m["duration_s"]),
        vehsPerHour=str(demand),
        departLane="best",
        departSpeed="max",
        **{
            "from": cfg["sumo"]["from_edge"],
            "to": cfg["sumo"]["to_edge"],
        },
    )

    ET.indent(root)

    ET.ElementTree(root).write(
        path,
        encoding="utf-8",
        xml_declaration=True,
    )


def simulate_sumo(cfg, demand, seed, folder):

    m = cfg["model"]

    folder.mkdir(parents=True, exist_ok=True)

    routes_path = folder / "flows.rou.xml"
    detectors_path = folder / "det.add.xml"
    output_path = folder / "e1.xml"

    create_routes(cfg, demand, routes_path)

    net_path = cfg["sumo"]["net"]

    net = sumolib.net.readNet(net_path)

    detectors = []

    for edge in net.getEdges():

        for lane in edge.getLanes():

            detectors.append((
                f"det_{lane.getID()}",
                lane.getID(),
                lane.getLength() / 2,
            ))

    write_e1_detectors(
        detectors,
        detectors_path,
        period_s=cfg["controller"]["window_s"],
        output_file="e1.xml",
    )

    run_sumo(
        net=net_path,
        routes=str(routes_path),
        additional=str(detectors_path),
        end_s=m["duration_s"],
        seed=seed,
    )

    df = read_e1_output(output_path)

    df = df[
        df["begin"] >= m["warmup_s"]
    ].copy()

    # Densitate aproximata din ocupanta E1.
    # Lungimea vehiculului SUMO este de 5 metri.
    vehicle_length_m = 5.0

    df["density_veh_km"] = (
        df["occupancy"] / 100
        * 1000 / vehicle_length_m
    )

    df["demand"] = demand

    return df


def bin_curve(df, width=5):

    df = df.copy()

    df["density_bin"] = (
        np.floor(df["density_veh_km"] / width)
        * width
    )

    return df.groupby(
        "density_bin",
        as_index=False,
    ).agg(
        density_veh_km=("density_veh_km", "mean"),
        flow_veh_h=("flow_veh_h", "mean"),
        samples=("flow_veh_h", "size"),
    )


def main():

    cfg = load_config("config/default.yaml")

    seed = cfg["experiment"]["base_seed"]

    scenarios = [
        "cerere_scazuta",
        "cerere_medie",
        "cerere_ridicata",
        "suprasarcina",
    ]

    demands = [
        cfg["scenarios"][name]["inflow_veh_h"]
        for name in scenarios
    ]

    out = Path("results/ca_sumo")
    out.mkdir(parents=True, exist_ok=True)

    ca_results = []
    sumo_results = []

    for demand in demands:

        print(f"\nCerere: {demand} veh/h")

        print("Simulare CA...")
        ca_results.append(
            simulate_ca(cfg, demand, seed)
        )

        print("Simulare SUMO...")
        sumo_results.append(
            simulate_sumo(
                cfg,
                demand,
                seed,
                out / f"sumo_{demand}",
            )
        )

    ca = pd.concat(ca_results, ignore_index=True)
    sumo = pd.concat(sumo_results, ignore_index=True)

    ca.to_csv(out / "ca_measurements.csv", index=False)
    sumo.to_csv(out / "sumo_measurements.csv", index=False)

    ca_curve = bin_curve(ca)
    sumo_curve = bin_curve(sumo)

    ca_curve.to_csv(out / "fd_ca.csv", index=False)
    sumo_curve.to_csv(out / "fd_sumo.csv", index=False)

    setup_style()

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(
        ca_curve["density_veh_km"],
        ca_curve["flow_veh_h"],
        "o-",
        label="CA - NaSch",
    )

    ax.plot(
        sumo_curve["density_veh_km"],
        sumo_curve["flow_veh_h"],
        "s-",
        label="SUMO - Krauss",
    )

    ax.set_xlabel("Densitate [veh/km/banda]")
    ax.set_ylabel("Flux [veh/h/banda]")
    ax.set_title("Diagrama fundamentala CA vs. SUMO")

    ax.legend()
    ax.grid(alpha=0.25)

    savefig(
        fig,
        "results/figures/fundamental_ca_sumo",
    )

    print("\nComparatie finalizata.")
    print("Masuratori CA:", len(ca))
    print("Masuratori SUMO:", len(sumo))
    print("\nDiagrama CA:")
    print(ca_curve.to_string(index=False))
    print("\nDiagrama SUMO:")
    print(sumo_curve.to_string(index=False))
    print("\nRezultate salvate in:", out)


if __name__ == "__main__":
    main()
