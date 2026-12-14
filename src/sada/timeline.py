"""Figura „adaptarea în timp”: o măsurătoare din jurnalul controllerului, cu
momentele deciziilor și ale perturbărilor marcate.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from .plotting import savefig, setup_style


def read_log(path: str | Path) -> pd.DataFrame:
    """Jurnalul JSONL scris de Controller.log, ca tabel (o linie pe decizie)."""
    rows = [
        json.loads(line)
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    return pd.DataFrame(rows)


def _default_action_text(action) -> str:
    """Transformă acțiunea controllerului într-un text scurt pentru figură."""
    if action is None:
        return ""

    if isinstance(action, list):
        parts = []
        for item in action[:2]:
            if isinstance(item, dict):
                seg = item.get("segment", "?")
                new_rule = item.get("new_rule", "?")
                parts.append(f"S{seg}->{new_rule}")
            else:
                parts.append(str(item))

        if len(action) > 2:
            parts.append(f"+{len(action) - 2}")

        return ", ".join(parts)

    if isinstance(action, dict):
        seg = action.get("segment", "?")
        new_rule = action.get("new_rule", "?")
        return f"S{seg}->{new_rule}"

    return str(action)


def plot_timeline(
    t,
    y,
    log: pd.DataFrame | None,
    path,
    ylabel: str,
    xlabel: str = "Timp",
    label: str | None = None,
    perturbations=(),
    title: str | None = None,
    extra_series: dict | None = None,
    action_text=None,
):
    """t, y: seria de desenat.
    log: jurnalul (coloanele t și action).
    perturbations: listă de (început, sfârșit, etichetă), desenate ca benzi gri.
    extra_series: {"etichetă": (t, y)} pentru comparația cu varianta fixă.
    action_text: funcție action -> text scurt pentru adnotări.
    """
    setup_style()
    fig, ax = plt.subplots(figsize=(8.2, 4.2))

    for t0, t1, lab in perturbations:
        ax.axvspan(t0, t1, color="0.85", zorder=0)
        ax.text(
            t0,
            1.0,
            f" {lab}",
            transform=ax.get_xaxis_transform(),
            va="top",
            fontsize=8,
            color="0.3",
        )

    ax.plot(t, y, lw=1.4, label=label or "adaptiv", color="C0")

    for name, (tt, yy) in (extra_series or {}).items():
        ax.plot(tt, yy, lw=1.2, ls="--", label=name)

    if log is not None and len(log) and "action" in log:
        dec = log[log["action"].notna()]
        levels = [0.04, 0.14, 0.24, 0.34]

        for i, (_, r) in enumerate(dec.iterrows()):
            ax.axvline(r["t"], color="C3", lw=0.8, alpha=0.7)

            if i < 12:  # limităm numărul de etichete
                txt_fn = action_text if action_text else _default_action_text
                txt = txt_fn(r["action"])
                txt = txt[:22]

                ax.text(
                    r["t"],
                    levels[i % len(levels)],
                    txt,
                    transform=ax.get_xaxis_transform(),
                    fontsize=6.5,
                    color="C3",
                    rotation=90,
                    ha="center",
                    va="bottom",
                    bbox=dict(facecolor="white", edgecolor="none", alpha=0.7, pad=0.5),
                    clip_on=False,
                )

        ax.plot([], [], color="C3", lw=0.8, label="decizie a controllerului")

    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)

    if title:
        ax.set_title(title)

    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    savefig(fig, path)
    return fig