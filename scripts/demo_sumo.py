
"""Demonstrarea simularii SUMO pentru proiectul P1."""

from pathlib import Path

import sumolib

from sada.config import load_config
from sada.p1.sumo_tools import (
    write_e1_detectors,
    run_sumo,
    read_e1_output,
)


def main():

    cfg = load_config("config/default.yaml")

    net_path = Path(cfg["sumo"]["net"])
    routes_path = Path(cfg["sumo"]["flows"])

    out_dir = Path("data/sumo")
    det_path = out_dir / "det.add.xml"
    output_path = out_dir / "e1.xml"

    net = sumolib.net.readNet(str(net_path))

    # 1. Configurarea detectoarelor E1
    detectors = []

    for edge in net.getEdges():
        for lane in edge.getLanes():

            lane_id = lane.getID()
            position = lane.getLength() / 2

            detectors.append(
                (f"det_{lane_id}", lane_id, position)
            )

    write_e1_detectors(
        detectors,
        det_path,
        period_s=60,
        output_file="e1.xml",
    )

    print(f"Detectoare generate: {len(detectors)}")

    # 2. Rularea simularii
    arrived = 0

    def on_step(traci, t):

        nonlocal arrived

        arrived += traci.simulation.getArrivedNumber()

        if int(t) % 600 == 0:
            print(
                f"Timp: {t:.0f} s | "
                f"Vehicule active: "
                f"{traci.vehicle.getIDCount()} | "
                f"Sosite: {arrived}"
            )

    print("Pornire simulare SUMO...")

    run_sumo(
        net=str(net_path),
        routes=str(routes_path),
        additional=str(det_path),
        end_s=3600,
        seed=1,
        on_step=on_step,
    )

    # 3. Citirea rezultatelor
    df = read_e1_output(output_path)

    if df.empty:
        raise RuntimeError("Nu exista masuratori SUMO.")

    # Conversie din m/s in km/h
    df["speed_km_h"] = df["speed_m_s"].where(
        df["speed_m_s"] >= 0
    ) * 3.6

    results_dir = Path("results")
    results_dir.mkdir(parents=True, exist_ok=True)

    csv_path = results_dir / "sumo_e1.csv"

    df.to_csv(csv_path, index=False)

    print("\nSimulare SUMO finalizata!")
    print(f"Vehicule sosite: {arrived}")
    print(f"Masuratori colectate: {len(df)}")
    print(f"Detectoare: {df['id'].nunique()}")
    print(f"Rezultate salvate: {csv_path}")

    print("\nPrimele masuratori:")
    print(df.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
