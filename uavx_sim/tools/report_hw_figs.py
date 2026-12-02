"""Hardware figures for the Stage 2 report (docs/report/fig/):

    fig7_power.png  Jetson Orin Nano Super power modes (results/jetson/power_sweep_20261128.txt)
    fig8_radio.png  ESP-NOW line-of-sight field series, 26 Nov (results/radio_field/field_points_clean.csv)

    cd uavx_sim && python3 tools/report_hw_figs.py
"""
import collections
import csv
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "report", "fig")
BLUE, LBLUE, GREEN, LGREEN, RED, GREY, ORANGE = "#2e75b6", "#9dc3e6", "#3b8e3b", "#a9d18e", "#c00000", "#7f7f7f", "#e07b22"


def _style(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=7)


def fig_power():
    t = open(os.path.join(ROOT, "results", "jetson", "power_sweep_20261128.txt")).read()
    P = re.findall(r"=== (.+?)\n.*?p50 ([\d.]+) ms, p95 [\d.]+ ms, p99 ([\d.]+) ms.*?power mean (\d+) mW, max (\d+) mW",
                   t, re.S)
    names = [p[0].replace("+", "+\n") for p in P]
    x = range(len(P))
    w = 0.38
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.6, 3.0))
    a.bar([i - w / 2 for i in x], [float(p[1]) for p in P], w, label="p50", color=BLUE)
    a.bar([i + w / 2 for i in x], [float(p[2]) for p in P], w, label="p99", color=LBLUE)
    a.axhline(100, color=RED, ls="--", lw=1)
    a.text(len(P) - 0.5, 96, "10 Hz camera frame budget (100 ms)", ha="right", va="top", fontsize=7, color=RED)
    a.set_ylim(0, 105)
    a.set_ylabel("detector time per frame (ms)", fontsize=8)
    a.set_title("Detector latency", fontsize=9)
    b.bar([i - w / 2 for i in x], [int(p[3]) / 1000 for p in P], w, label="mean", color=GREEN)
    b.bar([i + w / 2 for i in x], [int(p[4]) / 1000 for p in P], w, label="max", color=LGREEN)
    b.set_ylim(0, 25)
    b.set_ylabel("board power (W)", fontsize=8)
    b.set_title("Board power", fontsize=9)
    for ax in (a, b):
        ax.set_xticks(list(x))
        ax.set_xticklabels(names, fontsize=7)
        ax.legend(fontsize=7, loc="upper left")
        _style(ax)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig7_power.png"), dpi=200, facecolor="white")
    plt.close(fig)


def los_series():
    """26 Nov line-of-sight distance runs (status ok), grouped by distance; and the distances that never started."""
    rows = list(csv.DictReader(open(os.path.join(ROOT, "results", "radio_field", "field_points_clean.csv"))))
    sel = [r for r in rows if r["ts"].startswith("2026-11-26") and r["test"] == "distance"]
    ok = collections.defaultdict(list)
    for r in sel:
        if r["status"] == "ok":
            ok[float(r["dist_m"])].append(r)
    dead = sorted({float(r["dist_m"]) for r in sel if r["status"] == "no_run"} - set(ok))
    return ok, [d for d in dead if d > 100]


def fig_radio():
    ok, dead = los_series()
    ds = sorted(ok)
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.6, 3.0))
    for d in ds:
        a.plot([d] * len(ok[d]), [100 * float(r["pdr"]) for r in ok[d]], "o", ms=3.5, color=BLUE, alpha=0.8)
    a.plot(ds, [100 * sum(float(r["pdr"]) for r in ok[d]) / len(ok[d]) for d in ds], "-", color=BLUE, lw=1.2,
           label="mean of runs")
    for d in dead:
        a.plot(d, 0, "x", ms=6, color=RED, mew=1.5)
    if dead:
        a.text(dead[0], 7, "no link\n(run could\nnot start)", fontsize=6.5, color=RED, ha="center")
    for v, lab, col, x in ((70, "contact slots (0.7 R_COMM)", ORANGE, 66), (100, "R_COMM 100 m", GREY, 104)):
        a.axvline(v, color=col, ls=":", lw=1)
        a.text(x, 8, lab, fontsize=6.5, color=col, rotation=90, ha="right" if x < v else "left", va="bottom")
    a.set_ylim(-3, 105)
    a.set_xlim(0, 520)
    a.set_xlabel("distance (m)", fontsize=8)
    a.set_ylabel("packets delivered (%)", fontsize=8)
    a.set_title("Delivery vs distance (200 × 32 B at 10 Hz per run)", fontsize=9)
    a.legend(fontsize=7, loc="lower center")
    for d in ds:
        m = [float(r["rtt_mean_ms"]) for r in ok[d] if r["rtt_mean_ms"]]
        p = [float(r["rtt_p95_ms"]) for r in ok[d] if r["rtt_p95_ms"]]
        b.plot([d] * len(m), m, "o", ms=3.5, color=GREEN)
        b.plot([d] * len(p), p, "^", ms=3.5, color=LGREEN, mfc="none")
    b.plot([], [], "o", ms=3.5, color=GREEN, label="mean")
    b.plot([], [], "^", ms=3.5, color=LGREEN, mfc="none", label="p95")
    b.axvline(100, color=GREY, ls=":", lw=1)
    b.set_xlim(0, 520)
    b.set_ylim(0, 70)
    b.set_xlabel("distance (m)", fontsize=8)
    b.set_ylabel("round trip (ms)", fontsize=8)
    b.set_title("Latency vs distance", fontsize=9)
    b.legend(fontsize=7, loc="upper left")
    for ax in (a, b):
        _style(ax)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig8_radio.png"), dpi=200, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fig_power()
    fig_radio()
    print("wrote fig7_power.png, fig8_radio.png in", OUT)
