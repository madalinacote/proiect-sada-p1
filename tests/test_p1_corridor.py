import numpy as np

from sada.p1.corridor import Corridor
from sada.config import load_config


def make_corridor(inflow=0):
    cfg = load_config("config/default.yaml")
    cfg["model"].update(lanes=2, p=0.0)

    return Corridor(
        cfg,
        inflow_veh_h=inflow,
        rng=np.random.default_rng(42)
    )


def test_vehicle_conservation():
    cor = make_corridor(inflow=1800)

    for _ in range(1000):
        cor.step()

        active = np.count_nonzero(cor.road >= 0)

        assert cor.arrival_count == (
            active + cor.exit_count + cor.entry_queue
        )


def test_lane_change():
    cor = make_corridor()

    cor.road[0, 10] = 1
    cor.road[0, 11] = 0

    cor._change_lanes()

    assert cor.road[0, 10] == -1
    assert cor.road[1, 10] == 1


def test_incident():
    cor = make_corridor()

    cor.road[0, 10] = 0
    cor.block(0, 10, True)

    for _ in range(10):
        cor.step()

    assert cor.road[0, 10] == 0

    cor.block(0, 10, False)
    cor.step()

    assert cor.road[0, 10] == -1
    assert cor.road[0, 11] == 1


def test_speed_limits():
    cor = make_corridor(inflow=1800)

    for _ in range(500):
        cor.step()

        vehicles = cor.road[cor.road >= 0]

        assert np.all(vehicles <= cor.vmax)