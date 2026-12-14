
"""Genereaza coridorul drept SUMO pentru proiectul P1."""

from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

import sumolib

from sada.config import load_config
from sada.p1.sumo_tools import find_binary


def main():

    cfg = load_config("config/default.yaml")
    model = cfg["model"]

    length_m = float(model["length_m"])
    segment_m = float(model["segment_m"])
    lanes = int(model["lanes"])

    speed = (
        float(model["vmax"])
        * float(model["cell_m"])
        / float(model["dt_s"])
    )

    n_segments = int(length_m / segment_m)

    out_dir = Path("data/sumo")
    out_dir.mkdir(parents=True, exist_ok=True)

    nodes_path = out_dir / "coridor_drept.nod.xml"
    edges_path = out_dir / "coridor_drept.edg.xml"
    connections_path = out_dir / "coridor_drept.con.xml"
    net_path = out_dir / "coridor_drept.net.xml"

    # 1. Generarea nodurilor
    nodes = ET.Element("nodes")

    for i in range(n_segments + 1):
        ET.SubElement(
            nodes,
            "node",
            id=f"N{i}",
            x=str(i * segment_m),
            y="0",
            type="priority",
        )

    ET.ElementTree(nodes).write(
        nodes_path,
        encoding="utf-8",
        xml_declaration=True,
    )

    # 2. Generarea tronsoanelor
    edges = ET.Element("edges")

    for i in range(n_segments):
        ET.SubElement(
            edges,
            "edge",
            id=f"S{i}",
            numLanes=str(lanes),
            speed=str(speed),
            length=str(segment_m),
            **{
                "from": f"N{i}",
                "to": f"N{i + 1}",
            },
        )

    ET.ElementTree(edges).write(
        edges_path,
        encoding="utf-8",
        xml_declaration=True,
    )

    # 3. Conectarea benzilor intre tronsoane
    connections = ET.Element("connections")

    for i in range(n_segments - 1):
        for lane in range(lanes):
            ET.SubElement(
                connections,
                "connection",
                fromLane=str(lane),
                toLane=str(lane),
                **{
                    "from": f"S{i}",
                    "to": f"S{i + 1}",
                },
            )

    ET.ElementTree(connections).write(
        connections_path,
        encoding="utf-8",
        xml_declaration=True,
    )

    # 4. Construirea retelei SUMO
    subprocess.run(
        [
            find_binary("netconvert"),
            "--node-files", str(nodes_path),
            "--edge-files", str(edges_path),
            "--connection-files", str(connections_path),
            "--no-internal-links", "true",
            "--output-file", str(net_path),
        ],
        check=True,
    )

    # 5. Verificarea retelei generate
    net = sumolib.net.readNet(str(net_path))

    start = net.getEdge("S0")
    end = net.getEdge(f"S{n_segments - 1}")

    route, cost = net.getShortestPath(start, end)

    if not route:
        raise RuntimeError("Nu exista un traseu valid.")

    route_length = sum(edge.getLength() for edge in route)

    if abs(route_length - length_m) > 0.1:
        raise RuntimeError("Lungimea traseului este incorecta.")

    if any(edge.getLaneNumber() != lanes for edge in route):
        raise RuntimeError("Numarul de benzi este incorect.")

    print("\nCoridor SUMO generat cu succes!")
    print(f"Fisier: {net_path}")
    print(f"Lungime: {route_length:.1f} m")
    print(f"Tronsoane: {len(route)}")
    print(f"Benzi: {lanes}")
    print(f"Viteza maxima: {speed * 3.6:.1f} km/h")
    print(f"Intrare: {start.getID()}")
    print(f"Iesire: {end.getID()}")
    print("Traseu valid: DA")


if __name__ == "__main__":
    main()
