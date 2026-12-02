"""Figures for the Stage 2 technical report (docs/report/). Reads the result files in results/ and, for the
trajectory and timeline figures, runs two short simulations itself (deterministic per seed).

    cd uavx_sim && python3 tools/report_figures.py docs/report/fig

Writes fig1_system.png, fig2_software.png, fig3_robustness.png, fig4_trajectories.png, fig5_timeline.png,
fig6_rcomm.png. Same numbers as tools/report_metrics.py."""
import glob
import json
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")
NAVY, BLUE, ORANGE, GREEN, GREY, RED = "#1f3864", "#2e75b6", "#e07b22", "#3b8e3b", "#7f7f7f", "#c00000"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 200})


def load(tag):
    ps = [p for p in glob.glob(os.path.join(RES, f"org_categories_*{tag}.json"))
          if re.fullmatch(rf"org_categories_(r\d+_)?{re.escape(tag)}\.json", os.path.basename(p))]
    if not ps:
        raise SystemExit(f"missing result file for tag {tag} (run tools/org_categories.py first)")
    return json.load(open(ps[0]))["runs"]


FINAL = ["Y_n100", "Y_hn100", "Y_finn"]           # R_COMM 100, seeds 0-79, final code (round 40)


# ------------------------------------------------------------------ diagrams
def box(ax, x, y, w, h, title, lines=(), fc="#dce6f1", ec=NAVY, tc=NAVY, fs=8.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.3))
    ax.text(x + w / 2, y + h - 0.16, title, ha="center", va="top", fontsize=fs + 0.8, weight="bold", color=tc)
    for i, ln in enumerate(lines):
        ax.text(x + 0.1, y + h - 0.48 - i * 0.27, ln, ha="left", va="top", fontsize=fs, color="#222222")


def arrow(ax, a, b, label="", color=NAVY, rad=0.0, fs=7.6, both=False, lx=0.0, ly=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="<|-|>" if both else "-|>", mutation_scale=11, color=color, lw=1.3,
                                 connectionstyle=f"arc3,rad={rad}"))
    if label:
        ax.text((a[0] + b[0]) / 2 + lx, (a[1] + b[1]) / 2 + ly, label, ha="center", va="center", fontsize=fs,
                color=color, bbox=dict(fc="white", ec="none", pad=0.6))


def fig_system(path):
    fig, ax = plt.subplots(figsize=(7.2, 5.9))
    ax.set_xlim(0, 12); ax.set_ylim(0, 9.9); ax.axis("off")
    f = dict(fs=7.5)
    box(ax, 0.1, 6.0, 3.6, 3.75, "Ground control station", [
        "SearchStation planner (gcs.py)", "· 7 strips; spans merge on loss", "· relay-race relief, shadow",
        "· loss presumed at battery bound", "· apron tower: one take-off or", "  landing at a time + breaker",
        "· operator panel (fault drill)", "· acts only on packets received"], **f)
    box(ax, 4.3, 6.0, 3.4, 3.75, "Communication layer", [
        "team-simulated radio (comms.py)", "· link if 3-D distance ≤ R_COMM", "· loss 0.01 + 0.20 (d/R)^4 per hop",
        "· 20 ms per hop, 4 Mbit/s shared", "· min-ETX multi-hop routing", "· end-to-end ack and retries",
        "· gossip of undelivered reports", "· injected loss and outages"], fc="#e2efda", ec=GREEN, tc=GREEN, **f)
    box(ax, 8.3, 6.0, 3.6, 3.75, "UAV agents × 8 (7 + 1)", [
        "onboard autonomy (agent.py)", "· strip sweep, 2 passes at 25 m", "· data mule to a contact slot",
        "· if-lost takeover (briefed)", "· battery RTH, failsafe landing", "· separation: layers + R_SAFE",
        "· geofence clamp (3-area union)", "· roles: search, relief, shadow"], **f)
    box(ax, 0.1, 2.9, 7.6, 2.6, "Inputs read at start-up (judges may change them)", [
        "params.yaml: R_SAFE, R_COMM, T_MAX_BATTERY → thresholds, slots",
        "manifest.json (Gazebo): GCS pose, pads, fleet size, cameras",
        "geofence: forest + 100 m corridor + GCS apron (30 Nov)",
        "disturbances: scripted, or live from the panel / MAVLink"],
        fc="#f2f2f2", ec=GREY, tc="#404040", fs=7.3)
    box(ax, 8.3, 2.9, 3.6, 2.6, "Sensing payload", [
        "nadir gimbal camera 640 × 480,", "115° HFOV, 10 Hz",
        "ArUco + small-marker decoder", "pixel → ground, about 1 m error", "Jetson Orin Nano: 19 ms/frame"],
        fc="#fff2cc", ec=ORANGE, tc=ORANGE, **f)
    box(ax, 0.1, 0.1, 11.8, 2.3, "Flight and simulation back-ends (same planner code)", [
        "A. Python simulator (sim.py): kinematic UAVs in the organisers' world; deterministic; 45-min mission ≈ 1 min",
        "B. Organisers' uavsim (Gazebo Harmonic, ArduPilot Copter SITL, ROS 2 Humble) via gazebo/swarm_client.py:",
        "    MAVLink GUIDED setpoints, NAV_TAKEOFF / LAND on own pad (never RTL), camera via ROS 2, watchdog",
        "C. Fake ArduCopters (gazebo/fake_sitl_run.py): the full Gazebo client, 8 kinematic autopilots, ~1 min",
        "New since Stage 1: B and C, strip search + data mule, apron tower, battery-bound loss presumption"],
        fc="#f2f2f2", ec=GREY, tc="#404040", fs=7.3)
    arrow(ax, (3.75, 7.6), (4.25, 7.6), both=True)
    arrow(ax, (7.75, 7.6), (8.25, 7.6), both=True)
    ax.text(4.0, 8.75, "commands", fontsize=6.6, ha="center", va="center", rotation=90, color=NAVY)
    ax.text(8.0, 8.65, "heartbeats, reports", fontsize=6.6, ha="center", va="center", rotation=90, color=NAVY)
    arrow(ax, (10.1, 5.55), (10.1, 5.95), both=True)
    arrow(ax, (3.9, 5.55), (3.9, 5.95))
    arrow(ax, (6.0, 2.45), (6.0, 2.85), both=True)
    fig.tight_layout(pad=0.3)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def fig_software(path):
    fig, ax = plt.subplots(figsize=(7.2, 4.9))
    ax.set_xlim(0, 12); ax.set_ylim(0, 8.2); ax.axis("off")
    f = dict(fs=7.3)
    box(ax, 0.1, 6.5, 2.7, 1.55, "config.py", ["params.yaml +", "switches"], **f)
    box(ax, 3.2, 6.5, 2.8, 1.55, "sim.py  SwarmSim", ["64 ms step, faults,", "separation, apron"], **f)
    box(ax, 6.4, 6.5, 2.6, 1.55, "metrics.py", ["evaluator (truth),", "hidden from planner"], fc="#f2f2f2", ec=GREY,
        tc="#404040", **f)
    box(ax, 9.4, 6.5, 2.5, 1.55, "tools/", ["benchmarks, sweeps,", "report figures"], fc="#f2f2f2", ec=GREY,
        tc="#404040", **f)
    box(ax, 0.1, 3.4, 2.7, 2.3, "agent.py", ["Uav × N, onboard", "autonomy; sees only", "its own packets"], **f)
    box(ax, 3.3, 3.4, 2.6, 2.3, "comms.py", ["Network: links,", "min-ETX routing,", "loss, acks, gossip"],
        fc="#e2efda", ec=GREEN, tc=GREEN, **f)
    box(ax, 6.4, 3.4, 2.6, 2.3, "gcs.py", ["SearchStation:", "strips, relief,", "loss presumption"], **f)
    box(ax, 9.4, 3.4, 2.5, 2.3, "perception/", ["geo.py: ArUco,", "PnP, ground ray;", "small_marker.py"],
        fc="#fff2cc", ec=ORANGE, tc=ORANGE, **f)
    box(ax, 0.1, 0.1, 5.4, 2.6, "gazebo/swarm_client.py", [
        "GazeboSwarm, a SwarmSim subclass", "mav.py: pymavlink, one link per drone",
        "GUIDED setpoints 3 s ahead; LAND on pad", "ROS 2 camera images; watchdog; panel"], **f)
    box(ax, 6.0, 0.1, 2.9, 2.6, "Organisers' uavsim", ["Gazebo Harmonic,", "ArduPilot SITL,", "manifest, run log"],
        fc="#f2f2f2", ec=GREY, tc="#404040", **f)
    box(ax, 9.4, 0.1, 2.5, 2.6, "Outputs", ["results/*.json, *.md", "gazebo_runs/<UTC>/", "uavsim_runs/*.tar.gz"],
        fc="#f2f2f2", ec=GREY, tc="#404040", **f)
    arrow(ax, (2.85, 7.3), (3.15, 7.3))
    arrow(ax, (6.05, 7.3), (6.35, 7.3))
    arrow(ax, (4.0, 6.45), (1.8, 5.75), label="step", rad=0.1)
    arrow(ax, (2.85, 4.55), (3.25, 4.55), both=True)
    arrow(ax, (5.95, 4.55), (6.35, 4.55), both=True)
    ax.text(3.05, 5.2, "packets", fontsize=6.4, ha="center", va="center", rotation=90, color=NAVY)
    ax.text(6.15, 5.2, "packets", fontsize=6.4, ha="center", va="center", rotation=90, color=NAVY)
    arrow(ax, (10.6, 3.35), (10.6, 2.75), both=True, label="images in,\ndetections out", fs=6.4, lx=0.9)
    arrow(ax, (5.55, 1.4), (5.95, 1.4), both=True)
    ax.text(5.75, 2.05, "MAVLink", fontsize=6.4, ha="center", va="center", rotation=90, color=NAVY)
    arrow(ax, (8.95, 1.4), (9.35, 1.4))
    arrow(ax, (1.45, 2.75), (1.45, 3.35), both=True)
    fig.tight_layout(pad=0.3)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ------------------------------------------------------------------ results figures
def fig_robustness(path):
    rs = [r for t in FINAL for r in load(t)]
    groups = [("0\nbaseline", ["baseline"]),
              ("1\n(7 single-\ndisturbance\ncategories)", ["uav_failure", "failsafe_failure", "uav_radio_outage",
                                                            "swarm_blackout", "gcs_blackout", "packet_loss",
                                                            "battery_fault"]),
              ("2\ndouble UAV\nfailure", ["double_failure"]),
              ("7\ncombined\n(all at once)", ["combined"])]
    xs, pas, sit, rep, w10 = [], [], [], [], []
    for lab, cats in groups:
        g = [r for r in rs if r["category"] in cats]
        xs.append(lab)
        pas.append(100 * sum(r["pass"]["all"] for r in g) / len(g))
        sit.append(100 * sum(r["reported"] for r in g) / sum(r["targets"] for r in g))
        rep.append(sum(r["spawn_to_gcs_mean_s"] for r in g) / len(g))
        w10.append(100 * sum(r["within_10s_of_send"] or 0 for r in g) / max(1, sum(r["reported"] for r in g)))
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.0))
    i = range(len(xs))
    a.plot(i, sit, "o-", color=BLUE, label="sites reported (%)")
    a.plot(i, pas, "s-", color=ORANGE, label="runs passing every check (%)")
    a.plot(i, w10, "^--", color=GREEN, label="reports ≤ 10 s after able to send (%)")
    for k in i:
        a.annotate(f"{pas[k]:.1f}", (k, pas[k]), textcoords="offset points", xytext=(12, -11), ha="center",
                   fontsize=7, color=ORANGE)
    a.set_xticks(list(i)); a.set_xticklabels(xs, fontsize=7); a.set_ylim(85, 101)
    a.set_ylabel("%"); a.set_xlabel("simultaneous disturbances per run"); a.legend(fontsize=6.8, loc="lower left")
    a.set_title("(a) mission completion vs disturbance level", fontsize=8.5)
    b.bar(list(i), rep, color=[GREY, BLUE, BLUE, NAVY])
    for k in i:
        b.text(k, rep[k] + 3, f"{rep[k]:.0f} s", ha="center", fontsize=7.5)
    b.set_xticks(list(i)); b.set_xticklabels(xs, fontsize=7); b.set_ylabel("s")
    b.set_title("(b) site appears → report at the GCS (mean)", fontsize=8.5)
    fig.text(0.5, -0.02, "R_COMM 100 m, R_SAFE 20 m, 20 min battery; 80 runs per category (seeds 0-79), "
             "Python simulator, final code", ha="center", fontsize=7, color=GREY)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _record(cat, seed, dt=5.0):
    os.environ["UAVX_PROFILE"] = "stage2"
    os.environ.setdefault("UAVX_WORLD", "organiser")
    sys.path.insert(0, os.path.join(ROOT, "controllers", "swarm_supervisor"))
    sys.path.insert(0, HERE)
    import org_categories as O
    from uavx.sim import SwarmSim
    from uavx import agent as A
    script = [c for c in O.CATEGORIES if c[0] == cat][0][2]
    sim = SwarmSim(seed=seed, log=lambda m: None, script=[tuple(e) for e in script])
    tr, tl, nxt = {u.id: [] for u in sim.uavs}, [], 0.0
    while not sim.done:
        sim.step()
        if sim.t >= nxt:
            nxt += dt
            for u in sim.uavs:
                tr[u.id].append((u.pos[0], u.pos[1], u.status))
            mission = [u for u in sim.uavs if u.status in (A.ACTIVE, A.RTH)]
            conn = sum(1 for u in mission if sim.net.connected(u.id))
            spawned = sum(1 for s in sim.search.values() if sim.t >= s["spawn"])
            reported = sum(1 for p in sim.gcs.detections if p in sim.search)
            tl.append((sim.t, len(mission), conn, spawned, reported))
    sites = [(s["x"], s["y"], s["spawn"], sim.gcs.detections.get(p, {}).get("t_rx")) for p, s in sim.search.items()]
    from uavx import config as C
    return tr, tl, sites, C


def fig_trajectories(path):
    tr, tl, sites, C = _record("baseline", 0, dt=4.0)
    fig, ax = plt.subplots(figsize=(7.0, 5.6))
    for xmin, xmax, ymin, ymax in C.FENCE_RECTS:
        ax.add_patch(Rectangle((xmin, ymin), xmax - xmin, ymax - ymin, fc="none", ec=RED, lw=1.2, ls="--"))
    ax.add_patch(Rectangle((-500, -500), 1000, 1000, fc="#eef5ea", ec=GREEN, lw=0.8, zorder=0))
    w = (1000 - 30) / 7
    for k in range(8):
        ax.axvline(-485 + k * w, color=GREY, lw=0.4, alpha=0.5)
    cols = plt.cm.tab10.colors
    for i, (uid, pts) in enumerate(sorted(tr.items())):
        xs = [p[0] for p in pts if p[2] in ("ACTIVE", "RTH")]
        ys = [p[1] for p in pts if p[2] in ("ACTIVE", "RTH")]
        ax.plot(xs, ys, ".", ms=0.8, color=cols[i % 10], label=f"UAV{uid}" + (" (standby)" if uid == 8 else ""))
    for x, y, sp, rx in sites:
        ax.plot(x, y, "D", ms=5, color=GREEN if rx else RED, mec="black", mew=0.5)
        ax.annotate(f"{sp:.0f}→{rx:.0f} s" if rx else f"{sp:.0f} s", (x, y), xytext=(4, 3),
                    textcoords="offset points", fontsize=6)
    gx, gy, _ = C.GCS_POS
    ax.plot(gx, gy, "s", ms=7, color=ORANGE, mec="black")
    ax.annotate("GCS", (gx, gy), xytext=(-6, -14), textcoords="offset points", fontsize=7)
    for sx, sy in C.MULE_SLOTS:
        ax.plot(sx, sy, "*", ms=9, color="gold", mec="black", mew=0.5)
    ax.add_patch(plt.Circle((gx, gy), C.COMM_RANGE, fc="none", ec=BLUE, lw=0.8))
    ax.text(gx + 5, gy + C.COMM_RANGE + 8, f"R_COMM {C.COMM_RANGE:.0f} m", fontsize=6.5, color=BLUE)
    ax.set_aspect("equal"); ax.set_xlim(-650, 520); ax.set_ylim(-520, 520)
    ax.set_xlabel("x east (m)"); ax.set_ylabel("y north (m)")
    ax.legend(fontsize=6, markerscale=8, loc="upper left", ncol=2, framealpha=0.9)
    ax.set_title("Baseline, seed 0: flight paths of the 8 UAVs, 7 strips, geofence (red dashed), contact slots (★),\n"
                 "sites (◆, green = reported; label = appears → reported, sim s)", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def fig_timeline(path):
    fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.6), sharex=True)
    for cat, ls, lab in (("baseline", "-", "baseline"), ("combined", "--", "combined (all disturbances)")):
        _, tl, _, _ = _record(cat, 0, dt=5.0)
        t = [r[0] / 60 for r in tl]
        axs[0].plot(t, [r[3] for r in tl], ls, color=GREY, lw=1.2, label=f"sites appeared ({lab})")
        axs[0].plot(t, [r[4] for r in tl], ls, color=BLUE, lw=1.6, label=f"sites reported at GCS ({lab})")
        frac = [100 * r[2] / r[1] if r[1] else float("nan") for r in tl]
        k = 12
        sm = [sum(frac[max(0, j - k):j + 1]) / len(frac[max(0, j - k):j + 1]) for j in range(len(frac))]
        axs[1].plot(t, sm, ls, color=GREEN if cat == "baseline" else NAVY, lw=1.3, label=lab)
    axs[0].set_ylabel("sites"); axs[0].legend(fontsize=6.5, loc="upper left")
    axs[0].set_title("Seed 0: sites appearing vs reported, and share of airborne UAVs with a route to the GCS",
                     fontsize=8.5)
    for t0, t1, lab in ((10, 12, "swarm\nblackout"), (13.33, 16.33, "GCS\nblackout")):
        axs[1].axvspan(t0, t1, color=RED, alpha=0.08)
        axs[1].text((t0 + t1) / 2, 92, lab, fontsize=6, ha="center", color=RED)
    axs[1].set_ylabel("% with route (1-min mean)"); axs[1].set_xlabel("mission time (min)")
    axs[1].set_ylim(0, 100); axs[1].legend(fontsize=6.5, loc="upper right")
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def fig_rcomm(path):
    sets = [(30, ["Z_rc30"]), (35, ["Y_rc35"]), (40, ["Y_rc40"]), (50, ["Y_rc50"]), (100, ["Y_finn"]), (150, ["Y_rc150"])]
    xs, pas, rep, sep = [], [], [], []
    for r_, tags in sets:
        g = [r for t in tags for r in load(t) if 40 <= r["seed"] <= 49]
        xs.append(r_)
        pas.append(100 * sum(r["pass"]["all"] for r in g) / len(g))
        rep.append(sum(r["spawn_to_gcs_mean_s"] for r in g) / len(g))
        sep.append(min(r["min_separation_m"] for r in g))
    fig, a = plt.subplots(figsize=(6.4, 2.8))
    a.plot(xs, pas, "s-", color=ORANGE, label="runs passing every check (%)")
    a.set_ylim(80, 101); a.set_ylabel("% of 100 runs"); a.set_xlabel("R_COMM in params.yaml (m)")
    b = a.twinx()
    b.plot(xs, rep, "o--", color=BLUE, label="site → GCS mean (s)")
    b.set_ylabel("s"); b.set_ylim(150, 260); b.spines["right"].set_visible(True)
    for x, p in zip(xs, pas):
        a.annotate(f"{p:.0f}", (x, p), xytext=(0, 5), textcoords="offset points", ha="center", fontsize=7)
    h1, l1 = a.get_legend_handles_labels(); h2, l2 = b.get_legend_handles_labels()
    a.legend(h1 + h2, l1 + l2, fontsize=7, loc="lower right")
    a.set_title("Radio range sensitivity (seeds 40-49 × 10 categories each; closest approach ≥ "
                f"{min(sep):.1f} m everywhere)", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs", "report", "fig")
    os.makedirs(out, exist_ok=True)
    for name, fn in (("fig1_system", fig_system), ("fig2_software", fig_software), ("fig3_robustness", fig_robustness),
                     ("fig4_trajectories", fig_trajectories), ("fig5_timeline", fig_timeline), ("fig6_rcomm", fig_rcomm)):
        fn(os.path.join(out, name + ".png"))
        print("wrote", os.path.join(out, name + ".png"))
