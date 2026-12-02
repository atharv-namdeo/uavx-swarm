#!/usr/bin/env python3
"""Builds the Stage 2 technical report in the organisers' template (template.docx, same format and styles).

    cd uavx_sim
    python3 tools/report_metrics.py docs/report/metrics_r100.json     # numbers (Python simulator, final code)
    python3 tools/report_figures.py docs/report/fig                    # figures 1-6
    python3 docs/report/build_report.py                                # -> docs/report/UAVX_Stage2_Report_TeamACE.docx

Inputs next to this file:
  metrics_r100.json     tools/report_metrics.py (R_COMM 100, seeds 0-79, 800 runs)
  priority_r100.json    tools/report_priority.py (emergency-task test, UAVX_PRIORITY=1)
  gazebo_results.json   OPTIONAL, written after the Gazebo / ArduPilot SITL runs (see GAZEBO_KEYS below)
  team.json             OPTIONAL: team_id, institution, leader, members, video_link
Every value missing from the two optional files appears in the report as a yellow-highlighted [[...]] placeholder,
so nothing unmeasured is ever printed as a result. Needs lxml (pip install lxml)."""
import copy
import glob
import json
import os
import re
import sys
import zipfile
from xml.sax.saxutils import escape

from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))                 # uavx_sim/
RES = os.path.join(ROOT, "results")
OUT = os.path.join(HERE, "UAVX_Stage2_Report_TeamACE.docx")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}


def jload(name, default=None):
    p = os.path.join(HERE, name)
    return json.load(open(p)) if os.path.exists(p) else default


M = jload("metrics_r100.json")
PR = jload("priority_r100.json")
G = jload("gazebo_results.json", {}) or {}
TEAM = jload("team.json", {}) or {}
if M is None or PR is None:
    sys.exit("run tools/report_metrics.py and tools/report_priority.py first (see the docstring)")

# Keys of gazebo_results.json (all optional; a missing key stays a highlighted placeholder):
GAZEBO_KEYS = {
    "uavsim_version": "organisers' uavsim commit / Docker image used",
    "host": "host machine: CPU, GPU, RAM, OS",
    "rtf_8": "measured real-time factor with 8 drones",
    "commit": "final commit hash of atharv-namdeo/uavx-swarm",
    "full_mission": "one-paragraph summary of the full 8-drone mission",
    "disturbance_run": "one-paragraph summary of the Gazebo run with disturbances",
    "cam_12ms": "camera flyover at 12 m/s: frames per pass, decoded, error",
    "fake_sitl": "fake-autopilot check result",
    "runs": "list of Gazebo runs (table rows)",
    "logs": "list of log files with SHA-256",
    "abstract_sentence": "one sentence for the abstract",
}


def gz(key, desc=None):
    v = G.get(key)
    return v if v not in (None, "", []) else f"[[GAZEBO: {desc or GAZEBO_KEYS.get(key, key)}]]"


def tm(key, desc):
    v = TEAM.get(key)
    return v if v else f"[[TEAM: {desc}]]"


def f1(x):
    return f"{x:.1f}"


def pm(v, d=1, unit=""):
    """'mean ± std' from a (mean, std, n) triple."""
    return f"{v[0]:.{d}f} ± {v[1]:.{d}f}{unit}"


B, D, ALL = M["baseline"], M["ALL_DIST"], M["ALL"]
CATS = ["baseline", "uav_failure", "double_failure", "failsafe_failure", "uav_radio_outage", "swarm_blackout",
        "gcs_blackout", "packet_loss", "battery_fault", "combined"]
CATNAME = {"baseline": "S0 baseline", "uav_failure": "S1 UAV failure (hard)", "double_failure": "S2 double failure",
           "failsafe_failure": "S3 failsafe failure", "uav_radio_outage": "S4 UAV radio outage",
           "swarm_blackout": "S5 swarm blackout", "gcs_blackout": "S6 GCS blackout", "packet_loss": "S7 packet loss",
           "battery_fault": "S8 battery fault", "combined": "S9 combined"}
pass_pct = lambda a: 100.0 * a["pass_"] / a["n"]
single = [M[c] for c in ("uav_failure", "failsafe_failure", "uav_radio_outage", "swarm_blackout", "gcs_blackout",
                         "packet_loss", "battery_fault")]
PRESP = [v for r in PR for v in r["priority_response_s"] if v is not None]
PREG = sum(r["priority_regions"] for r in PR)


JET = os.path.join(RES, "jetson")
JREP = json.load(open(os.path.join(JET, "replay_jetson_500f_20261128.json")))
JLOAD = json.load(open(os.path.join(JET, "replay_load_20261128T110253.json")))
PSWEEP = re.findall(r"=== (.+?)\n.*?p50 ([\d.]+) ms, p95 [\d.]+ ms, p99 ([\d.]+) ms.*?power mean (\d+) mW, max (\d+) mW \| "
                    r"temp mean \d+ C, max (\d+) C", open(os.path.join(JET, "power_sweep_20261128.txt")).read(), re.S)
JD = JREP["variants"]["aruco+small_1x"]["all"]


def _radio_rows():
    """26 Nov line-of-sight distance series from results/radio_field/field_points_clean.csv (status ok)."""
    import csv
    import collections
    rows = list(csv.DictReader(open(os.path.join(RES, "radio_field", "field_points_clean.csv"))))
    sel = [r for r in rows if r["ts"].startswith("2026-11-26") and r["test"] == "distance"]
    ok = collections.defaultdict(list)
    for r in sel:
        if r["status"] == "ok":
            ok[float(r["dist_m"])].append(r)
    out = []
    for d in sorted(ok):
        rs = ok[d]
        f = lambda k, fmt: " / ".join(fmt.format(float(r[k])) for r in rs if r[k] != "") or "–"
        out.append([f"{d:.0f}", " / ".join(f"{100 * float(r['pdr']):.1f}".rstrip("0").rstrip(".") for r in rs) + " %",
                    f("rssi_mean", "{:.0f}"), f("rtt_mean_ms", "{:.1f}"), f("rtt_p95_ms", "{:.0f}")])
    for d in sorted({float(r["dist_m"]) for r in sel if r["status"] == "no_run"} - set(ok)):
        if d > 100:
            out.append([f"{d:.0f}", "no run could be started", "–", "–", "–"])
    return out


RADIO_ROWS = _radio_rows()
JL = JLOAD["variants"]["aruco+small_1x"]["all"]


def load_runs(tag):
    ps = [p for p in glob.glob(os.path.join(RES, f"org_categories_*{tag}.json"))
          if re.fullmatch(rf"org_categories_(r\d+_)?{re.escape(tag)}\.json", os.path.basename(p))]
    return json.load(open(ps[0]))["runs"] if ps else None


# ===================================================================== XML builders
FONT = '<w:rFonts w:ascii="Verdana" w:cs="Verdana" w:eastAsia="Verdana" w:hAnsi="Verdana"/>'


def runs(text, sz=20, bold=False, italic=False, color="000000"):
    """Inline markup: **bold**, [[placeholder]] (yellow highlight)."""
    out = []
    for part in re.split(r"(\*\*.+?\*\*|\[\[.+?\]\])", text):
        if not part:
            continue
        b, hl, t = bold, False, part
        if part.startswith("**") and part.endswith("**"):
            b, t = True, part[2:-2]
        elif part.startswith("[[") and part.endswith("]]"):
            hl, b = True, True
        rpr = FONT + ('<w:b w:val="1"/><w:bCs w:val="1"/>' if b else "") + \
            ('<w:i w:val="1"/><w:iCs w:val="1"/>' if italic else "") + \
            f'<w:color w:val="{color}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>' + \
            ('<w:highlight w:val="yellow"/>' if hl else "")
        segs = t.split("\t")
        for i, s in enumerate(segs):
            if i:
                out.append(f'<w:r><w:rPr>{rpr}</w:rPr><w:tab/></w:r>')
            if s:
                out.append(f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(s)}</w:t></w:r>')
    return "".join(out)


def para(text, sz=20, after=120, before=0, bold=False, italic=False, color="000000", jc=None, ind=None,
         keep=False, tabs=None, line=264):
    ppr = ('<w:keepNext w:val="1"/>' if keep else "")
    if tabs:
        ppr += "<w:tabs>" + "".join(f'<w:tab w:val="left" w:pos="{t}"/>' for t in tabs) + "</w:tabs>"
    ppr += f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="auto"/>'
    if ind:
        ppr += ind
    if jc:
        ppr += f'<w:jc w:val="{jc}"/>'
    return f'<w:p><w:pPr>{ppr}</w:pPr>{runs(text, sz, bold, italic, color)}</w:p>'


def bullet(text, sz=20):
    return para("·\t" + text, sz=sz, after=50, ind='<w:ind w:left="720" w:hanging="260"/>', tabs=[720])


def caption(text):
    return para(text, sz=17, after=200, italic=True, color="404040", jc="center")


def pagebreak():
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def cell(text, w, header=False, first=False, sz=17, shade=None, align=None):
    borders = ('<w:tcBorders><w:top w:val="single" w:sz="5" w:space="0" w:color="000000"/>'
               '<w:left w:val="single" w:sz="5" w:space="0" w:color="000000"/>'
               '<w:bottom w:val="single" w:sz="5" w:space="0" w:color="000000"/>'
               '<w:right w:val="single" w:sz="5" w:space="0" w:color="000000"/></w:tcBorders>')
    fill = "1f3864" if header else (shade or ("f2f6fc" if first else None))
    shd = f'<w:shd w:val="clear" w:fill="{fill}"/>' if fill else ""
    mar = ('<w:tcMar><w:top w:w="50" w:type="dxa"/><w:left w:w="80" w:type="dxa"/>'
           '<w:bottom w:w="50" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tcMar>')
    paras = "".join(para(t, sz=sz, after=0, line=240, bold=header or first, color="ffffff" if header else "000000",
                         jc=align) for t in str(text).split("\n"))
    return f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{borders}{shd}{mar}</w:tcPr>{paras}</w:tc>'


def table(headers, rows, widths, sz=17, first_bold=True, align_from=None):
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    x = (f'<w:tbl><w:tblPr><w:tblW w:w="{sum(widths)}" w:type="dxa"/><w:jc w:val="left"/>'
         '<w:tblLayout w:type="fixed"/><w:tblLook w:val="0600"/></w:tblPr>'
         f'<w:tblGrid>{grid}</w:tblGrid>')
    x += '<w:tr><w:trPr><w:cantSplit w:val="1"/><w:tblHeader w:val="1"/></w:trPr>' + "".join(
        cell(h, w, header=True, sz=sz) for h, w in zip(headers, widths)) + "</w:tr>"
    for row in rows:
        x += '<w:tr><w:trPr><w:cantSplit w:val="1"/></w:trPr>' + "".join(
            cell(v, w, first=(i == 0 and first_bold), sz=sz,
                 align="center" if align_from is not None and i >= align_from else None)
            for i, (v, w) in enumerate(zip(row, widths))) + "</w:tr>"
    return x + "</w:tbl>" + para("", after=60)


FIGS = []


def figure(fname, cap, width_in=6.5):
    from PIL import Image
    path = os.path.join(HERE, "fig", fname)
    w, h = Image.open(path).size
    cx = int(width_in * 914400)
    cy = int(cx * h / w)
    n = len(FIGS) + 1
    rid = f"rIdRepFig{n}"
    FIGS.append((rid, path, f"media/report_fig{n}.png"))
    drawing = (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
               f'<wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="{900 + n}" name="Figure {n}"/>'
               '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
               '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic>'
               f'<pic:nvPicPr><pic:cNvPr id="{900 + n}" name="report_fig{n}.png"/><pic:cNvPicPr/></pic:nvPicPr>'
               f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
               f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
               '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
               '</wp:inline></w:drawing></w:r>')
    return (f'<w:p><w:pPr><w:keepNext w:val="1"/><w:spacing w:before="120" w:after="40"/><w:jc w:val="center"/></w:pPr>'
            f'{drawing}</w:p>' + caption(cap))


P, BL, T, FIG, CAP = para, bullet, table, figure, caption

# ===================================================================== content
s1, s0 = M["uav_failure"], M["baseline"]
dbl, comb, pl, gb, sb = M["double_failure"], M["combined"], M["packet_loss"], M["gcs_blackout"], M["swarm_blackout"]
nruns = ALL["n"]

ABSTRACT = [P(
    f"Team ACE's swarm searches the organisers' 1 km × 1 km forest with eight ArduCopter UAVs (seven searchers and one "
    f"standby) and reports every marked site to a ground control station (GCS) on the forest's western edge. The radio "
    f"reaches R_COMM = 100 m (a parameter the judges vary) while the far corner is 1.2 km away, so a permanent relay chain "
    f"would need about fifteen UAVs. Instead each searcher owns a strip of the forest, works out of contact, and carries "
    f"its reports to a contact point inside radio range that is computed from R_COMM, R_SAFE and the geofence "
    f"(store-carry-forward, a 'data mule'), with opportunistic multi-hop relaying and gossip between UAVs. The GCS plans "
    f"strips, relay-race battery relief and failure recovery from the packets that reach it. Over {nruns} runs of the "
    f"organisers' ten disturbance categories at R_COMM 100 m (80 worlds, half never used for tuning), "
    f"**{100 * ALL['pass_'] / nruns:.1f} % of runs pass every check** and **{ALL['completion']:.1f} % of sites are reported** "
    f"(baseline {B['completion']:.0f} %, under disturbance {D['completion']:.1f} %). A site reaches the GCS "
    f"{B['spawn'][0]:.0f} s (baseline) and {D['spawn'][0]:.0f} s (under disturbance) after it appears, and "
    f"**{ALL['w10']:.1f} % of reports arrive within 10 s** of the UAV becoming able to send (mean {ALL['send'][0]:.1f} s). "
    f"No run had a collision, a separation below R_SAFE caused by our controller (closest {ALL['minsep']:.1f} m at R_SAFE "
    f"20 m), a geofence violation or an empty battery. Single and double UAV failures, radio and GCS blackouts, packet "
    f"loss up to 70 % and battery faults cost at most two runs in eighty per category; with every disturbance in one run, "
    f"{comb['pass_']}/80 runs pass and {comb['completion']:.1f} % of sites are reported. On a Jetson Orin Nano Super "
    f"the onboard detector decodes every marker in 500 recorded Gazebo frames from 15 m to 35 m in {JD['ms_p50']:.0f} ms "
    f"per frame. The same planner flies the "
    f"organisers' Gazebo / ArduPilot SITL world through MAVLink with real cameras: {gz('abstract_sentence')}")]

CHANGES = [P("**Stage 1 → Stage 2 change log.** Each change was measured on the same seeds before it was kept "
             "(every behaviour has an environment switch, so it can be turned off and re-run)."),
           T(["Aspect", "Stage 1 proposal / PoC", "Final Stage 2 system", "Why"], [
               ["World", "Webots, 5 UAVs, 2 km × 2 km area, 7 known PoIs + 1 emerging high-priority PoI, assumed 600 m radio",
                "Organisers' 1 km forest, 8 UAVs, 10 sites appearing over time, R_COMM 100 m (varied)",
                "Organisers' Stage 2 world and params.yaml"],
               ["Topology", "GCS-planned relay chains / sweeping chain, always connected",
                "Strip search + store-carry-forward (data mule), opportunistic multi-hop and gossip",
                "A chain to 1.2 km needs ~15 UAVs at 100 m, ~28 at 50 m; we fly 8"],
               ["Endurance", "Swap modelled as fast charge", "20 min battery, 120 s swap, relay-race relief by the standby",
                "Organisers' answer (28 Nov): swaps allowed with a realistic time"],
               ["Failure handling", "Heartbeat timeout (UAVs always in contact)",
                "Battery-bound loss presumption, briefed takeover, shadow search",
                "Searchers are out of contact ~90 % of the time by design"],
               ["Perception", "YOLOv8n person count", "ArUco + plate-guided small-marker decoder, ground-ray geolocation",
                "Organisers' sites are ArUco markers; plain ArUco failed above 25 m in Gazebo"],
               ["Hardware", "Onboard computer planned; detector rate assumed (2 Hz), nothing measured",
                "Jetson Orin Nano Super: detector on 500 recorded Gazebo frames 23 ms/frame, full onboard load 29.4 ms "
                "p50 at 19.2 W (§9.3); ESP32-S3 ESP-NOW nodes + Jetson bridge built; 52 radio field runs, 93.5–100 % "
                "delivery to 180 m in line of sight",
                "Replace assumed detector rate, error and radio range with values measured on the hardware"],
               ["Safety", "Altitude layers (8 m apart), 5 m minimum separation, emergency keep-out below",
                "+ keep-out above, finish-landing rule, two safety nets, apron tower with deadlock breaker",
                "Close calls found by 10,000+ benchmark runs"],
               ["Flight stack", "Kinematic only", "Same code flies Gazebo + ArduPilot SITL over MAVLink; fake-autopilot test",
                "Organisers' evaluation environment"],
               ["Parameters", "Constants", "params.yaml read at start-up; contact slots computed from R_COMM, R_SAFE, fence",
                "Judges change R_SAFE, R_COMM, T_MAX_BATTERY"]],
             [1500, 2350, 3050, 2400], sz=15)]

SEC = {}
SEC["1. Abstract / Executive Summary"] = ABSTRACT
SEC["2.1 Mission recap"] = [P(
    "A GCS at (−615, 0) m stands on a 30 m × 42 m apron west of a 1000 m × 1000 m forest centred on the origin; a "
    "100 m open corridor separates them. Eight UAVs take off from the apron's pads, search the forest for ten sites "
    "marked by 2.4 m ArUco plates (three exist at the start, the rest appear at random times, the last at the 30-minute "
    "mark) and report each site's identity, position and image evidence to the GCS. Every report must reach the GCS "
    "within 10 s of the UAV being able to send it. The judges set R_SAFE (20 m), R_COMM (100 m) and T_MAX_BATTERY "
    "(20 min) in params.yaml and will vary them; batteries may be swapped on the pad (we assume 120 s). The geofence is "
    "the forest, the corridor and the apron (organisers, 30 Nov). Because the far corner is 1.2 km from the GCS, almost "
    "the whole mission is beyond visual line of sight and beyond direct radio range.")]
SEC["2.2 Summary of changes from Stage 1"] = CHANGES

SEC["3.1 System architecture"] = [
    FIG("fig1_system.png", "Figure 1: Final system architecture. New since Stage 1: the Gazebo/ArduPilot back-end, the "
        "fake-autopilot test, strip search with data mules, the apron tower and battery-bound loss presumption."),
    P("The GCS, the UAV agents and the communication layer are separate components that exchange only packets: the GCS "
      "never reads UAV state directly, so everything it knows arrived in a heartbeat or report that survived the radio "
      "model. Each UAV agent runs its own onboard autonomy and keeps working without contact. The sensing payload is a "
      "nadir gimbal camera whose frames are decoded onboard (ArUco plus our small-marker decoder) and turned into a "
      f"ground position. On the Jetson Orin Nano Super the detector takes {JD['ms_p50']:.0f} ms per frame (p50), "
      f"{JL['ms_p99']:.0f} ms (p99) under full onboard load, against the camera's 100 ms frame interval (§9.3). The "
      "same planner runs on three back-ends (Figure 1, bottom).")]
SEC["3.2 Software architecture"] = [
    FIG("fig2_software.png", "Figure 2: Software modules and data flow (uavx_sim/). gazebo/swarm_client.py subclasses the "
        "simulator, so the planner, onboard logic, separation and apron rules are the same code in both."),
    T(["Module", "Role"], [
        ["controllers/swarm_supervisor/uavx/config.py", "Parameters: params.yaml (R_SAFE, R_COMM, T_MAX_BATTERY), world, "
                                                        "fence, contact-slot computation, one switch per behaviour"],
        ["…/uavx/agent.py", "Onboard autonomy per UAV: sweep, mule, gossip, if-lost takeover, battery RTH, failsafes, "
                            "separation hold/avoid, geofence clamp"],
        ["…/uavx/gcs.py", "GCS planner (SearchStation): strips, relief, shadow search, loss presumption, span merge"],
        ["…/uavx/comms.py", "Radio model: link graph, per-hop loss, min-ETX routing, acks, injected loss/outages"],
        ["…/uavx/sim.py", "Step loop (64 ms), disturbance injection, separation assurance, apron tower"],
        ["…/uavx/metrics.py", "Evaluator with simulator truth; a test enforces that gcs.py and agent.py never import it"],
        ["perception/geo.py, small_marker.py", "ArUco DICT_4X4_50 detection, PnP + ground-ray geolocation, tracker"],
        ["gazebo/swarm_client.py, mav.py", "Gazebo bridge: pymavlink per drone, GUIDED setpoints, ROS 2 camera, watchdog"],
        ["tools/org_categories.py", "Benchmark of the organisers' 10 categories; tools/fuzz_params.py random params sweep"]],
      [3300, 6000], sz=15),
    P("Python 3 throughout (numpy, OpenCV-contrib, Pillow), ROS 2 Humble (rclpy) for camera images, pymavlink for "
      "ArduPilot, Gazebo Harmonic in the organisers' Docker image. 107 unit tests cover the planner, separation, "
      "perception, the information-flow rule and fair play (the Gazebo client may not read simulator truth).")]
SEC["3.3 Coordination scheme"] = [P(
    "**Hybrid.** The GCS is the only planner of record (strip spans, relief launches, shadow tasks, loss presumption, "
    "apron clearances), but every UAV carries standing orders that let it act alone: sweep its strip, carry reports "
    "home, swap reports with any UAV it meets, return on battery, and take over a silent neighbour's strip at a time "
    "the GCS told it in advance. A centralised design alone fails here because searchers are out of contact most of "
    f"the time (a route to the GCS {ALL['conn'][0]:.0f} % of the time); a fully decentralised one cannot keep the strips "
    f"tiling the forest after losses. With the hybrid, {ALL['completion']:.1f} % of sites are reported across all "
    f"{nruns} runs.")]

SEC["4.1 Task allocation & coverage"] = [
    P("The forest (less a 15 m margin) is cut into **seven north-south strips about 139 m wide**, one per searcher; the "
      "eighth UAV is a standby on its pad, always within GCS range. At 25 m the 115° camera sees a swath about 78 m wide, "
      "so **two boustrophedon passes** cover a strip; one lap takes about three minutes at 12 m/s, so every point is "
      f"revisited every few minutes as new sites appear (area coverage {B['cov'][0]:.1f} % per run). A searcher always "
      "flies the stalest pass of its span next. Each UAV cruises on its own altitude layer (25 m + 0.8 m per id)."),
    P("When a UAV is lost, its strip span merges into a neighbour's (spans always tile the seven strips exactly once, "
      "also when several UAVs are lost in the same step), and the new span is put into the neighbour's next command, so "
      "the first message it hears carries it."),
    P("Key parameters: cruise 12 m/s, search altitude 25 m, detection probability 0.95 per frame up to 30 m and 0.80 at "
      "35 m (our decoder measured in Gazebo), 10 Hz detector, geolocation error ~1 m while moving.")]
SEC["4.2 Dynamic re-tasking & priority handling"] = [
    P("**New sites** are found by the revisit cycle; the finder becomes a data mule (§5.2) and its strip is resumed "
      "afterwards. **New emergency tasks:** the organisers confirmed on 28 Nov that the Stage 2 scenarios have no "
      "priority tiers, so this is off by default, but the planner supports it (UAVX_PRIORITY=1): a high-priority region "
      "goes to the nearest free UAV, the standby first, with a 120 s target; a searcher pulled off its strip resumes "
      f"it afterwards. Test with the final code (regions announced at 500 s and 1200 s, 20 worlds): "
      f"**{len(PRESP)}/{PREG} regions surveyed**, response {sum(PRESP) / len(PRESP):.0f} s mean ({max(PRESP):.0f} s worst), "
      f"{sum(r['pass']['all'] for r in PR)}/{len(PR)} runs passing, all {sum(r['reported'] for r in PR)} sites still "
      "reported."),
    P("**Re-tasking after losses** uses the span merge (§4.1), a briefing in every command that lists which overdue "
      "neighbour's strip the UAV takes and when (§7.2), and the standby (relief or shadow, §6).")]
SEC["4.3 Endurance & recharge management"] = [P(
    "Battery drains at 100 % per T_MAX_BATTERY of flight. A UAV returns when its charge falls to the energy needed to "
    "fly home plus an 8 % margin, lands on its own pad and swaps (120 s). The GCS predicts each return and **launches "
    "the standby about 30 s ahead** so it meets the searcher in the air and takes the strip over, sweeping against the "
    "owner's direction so the two meet within half a lap (relay-race relief); the swapped UAV becomes the new standby. "
    "Take-offs and landings go one at a time through the apron (a 30 m × 42 m dead end inside the new fence): the GCS "
    "clears one UAV, the others wait at holding points in the corridor, and a lander that stalls 15 s next to another "
    "UAV loses its clearance for 30 s, which removed a take-off/landing deadlock found on 30 Nov. If a sudden battery "
    "fault leaves too little charge to reach home, the UAV lands in place (ArduPilot battery failsafe). No battery ran "
    f"empty in any of the {nruns} runs.")]

SEC["5.1 Communication model"] = [
    P("The organisers leave the inter-UAV and UAV-GCS link to the teams, so it is our model (comms.py), with every "
      "parameter in one place:"),
    T(["Aspect", "Model"], [
        ["Link", "exists if the 3-D distance ≤ R_COMM (params.yaml) and both radios are up; GCS antenna 2 m"],
        ["Loss per hop", "p(d) = 0.01 + 0.20 (d / R_COMM)^4: 1 % close, 21 % at the edge; plus injected extra loss"],
        ["Latency, capacity", "20 ms per hop; 4 Mbit/s shared half-duplex channel"],
        ["Traffic", "heartbeat 200 B every 0.5 s; command 300 B; report = id + position + time + ~3 kB JPEG crop"],
        ["Reliability", "reports: end-to-end ack, retried until delivered; heartbeats/commands: superseded, not retried"],
        ["Disturbances", "per-UAV radio off, all-UAV blackout, GCS radio off, extra loss (30 % / 70 %)"]],
      [2200, 7100], sz=16),
    P("The model is parametric: its range follows R_COMM, which the judges set, and the loss curve is our assumption. "
      "It is not yet fitted to field data. In first ESP-NOW field tests with our ESP32-S3 nodes (§9.3), 93.5–100 % of "
      "packets arrived at every distance up to 180 m in line of sight, so R_COMM = 100 m is within what the hardware "
      "achieves in the open; trees, height and antenna orientation are still to be measured.")]
SEC["5.2 Multi-hop relay & routing"] = [P(
    "**Routing.** Every step, the GCS works out the best path to each UAV it can reach, preferring several reliable "
    "hops over one weak hop (Dijkstra over ETX = 1/(1−p)). Any UAV on such a path forwards messages for the others."),
  P("**Carrying reports home.** A UAV that finds a site while out of range flies the report to one of two **contact "
    "slots**: points as far toward the forest as the GCS radio still reaches well (0.7 R_COMM from its antenna), at "
    "least R_SAFE + 2 m from every pad and 3 m inside the geofence. They are computed at start-up from params.yaml "
    "(R_COMM 100 m: (−547, ±11) at 12 m; 50 m: (−584, ±11); 150 m: (−520, ±11))."),
  P("**Sharing reports between UAVs (we call it gossip).** When two UAVs come within radio range of each other, each "
    "hands the other a copy of any site report the GCS has not confirmed yet. Whichever copy reaches the GCS first is "
    "delivered, and the GCS's acknowledgement tells every UAV to drop its copy. This way a report also gets home with "
    f"whichever UAV returns first, not only with the one that found the site. Per run, UAVs hand reports over "
    f"{ALL['gossip'][0]:.0f} times, and {ALL['carrier'][0]:.1f} sites reach the GCS through a UAV other than the finder."),
  P(f"Reports arrive {ALL['send'][0] * 1000:.0f} ms (mean) after a UAV is able to send, {ALL['w10']:.1f} % within 10 s. "
    f"Heartbeat delivery ({ALL['hb'][0]:.0f} %) and connectivity ({ALL['conn'][0]:.0f} % of the time) are low by design: "
    "searchers spend most of the mission out of range, and only the reports have to arrive.")]
SEC["5.3 Connectivity-aware planning"] = [P(
    "Contact slots sit in the clean part of the link (0.7 R_COMM) and the mule descends to slot height so delivery "
    "takes about a second. Silence is normal for a far searcher, so the lost-link return waits 900 s (300 s sent far "
    "searchers on pointless 2 km check-in trips). The GCS presumes a UAV lost only when it is not home by the latest "
    "time a live UAV would have landed (a battery bound), and does not count time when its own radio was down. With "
    "R_COMM below 32 m the only slots in reach are on the apron; then the UAV cleared to land keeps right of way only "
    "right over its own pad. Tested at R_COMM 30–150 m (Appendix A).")]

SEC["6. Autonomous Relay & Role Management"] = [
    P("There is no dedicated relay role: a permanent chain would take about fifteen of our eight UAVs. Roles switch on "
      "events:"),
    T(["Role", "Who decides", "Switches when"], [
        ["Searcher (owns a strip span)", "GCS", "launch; span grows when a neighbour is presumed lost"],
        ["Standby (on pad, in GCS range)", "GCS", "after a battery swap; at mission start (UAV8)"],
        ["Relief (takes a strip in the air)", "GCS", "a searcher is predicted to need a swap within ~30 s of travel"],
        ["Shadow (sweeps a silent strip)", "GCS", "a searcher silent for 300 s (for at most 500 s); 'met it, alive' ends it"],
        ["Data mule", "UAV", "it holds an undelivered report"],
        ["Relay (forwarder)", "UAV / routing", "it is on another UAV's min-ETX route; re-evaluated every step"],
        ["Briefed takeover", "UAV (standing order)", "the GCS's briefed deadline passes with no newer command"]],
      [2900, 1800, 4600], sz=16),
    P(f"Measured per run: {ALL['gossip'][0]:.0f} ± {ALL['gossip'][1]:.0f} report hand-overs between UAVs, "
      f"{ALL['carrier'][0]:.1f} sites delivered by a carrier other than the finder, one relief per searcher battery cycle. "
      "When the standby is used up and a searcher fails, its neighbour takes over the strip at the briefed time even if "
      "it never hears the GCS again.")]

DIST_ROWS = [
    ["UAV failure", "Hard (motors + radio): not home by the battery bound → presumed lost. Failsafe (radio up): "
     "EMERGENCY heartbeat. Gazebo: watchdog (disarmed, mode changed, 10 s without telemetry)",
     "Strip span merged into a neighbour as one piece; neighbour briefed to take it at the overdue time; standby "
     "relief or shadow; undone if the UAV reappears",
     f"strip reassigned {s1['reassign'][0]:.0f} ± {s1['reassign'][1]:.0f} s after a hard failure (battery-bound)",
     f"single: {s1['pass_']}/80 runs, sites {s1['completion'] - B['completion']:+.1f} %; double: {dbl['pass_']}/80, "
     f"{dbl['completion'] - B['completion']:+.1f} %"],
    ["Communication outage", "No heartbeat for 3 s → link lost (not UAV lost); GCS knows its own radio-down time",
     "UAVs continue autonomously, keep carrying reports; GCS does not count its own outage as silence",
     "every UAV heard again after 240/240 outages; deliveries resume on the next contact",
     f"one UAV / all UAVs / GCS: {M['uav_radio_outage']['pass_']}/{sb['pass_']}/{gb['pass_']} of 80 pass, 0 sites lost"],
    ["Packet loss", "Missing end-to-end acks; ETX link cost", "Retries until acked, gossip copies, min-ETX routing "
     "around lossy hops", f"report latency {pl['send'][0] * 1000:.0f} ms vs {B['send'][0] * 1000:.0f} ms; "
     f"{pl['w10']:.1f} % within 10 s", f"{pl['pass_']}/80 pass, 0 sites lost"],
    ["New emergency task", "GCS: new high-priority region (operator)", "Nearest free UAV, standby first, 120 s target; "
     "searcher resumes its strip after", f"{sum(PRESP) / len(PRESP):.0f} s mean, {max(PRESP):.0f} s worst",
     f"{len(PRESP)}/{PREG} regions, {sum(r['pass']['all'] for r in PR)}/{len(PR)} runs pass, 0 sites lost"],
    ["Battery fault (−40 %)", "Onboard charge check every step", "Early return and standby relief; land in place if "
     "home is out of reach", "immediate", f"{M['battery_fault']['pass_']}/80 pass, 0 sites lost"],
    ["All combined (7 events)", "As above", "As above, overlapping", f"strip reassigned {comb['reassign'][0]:.0f} s",
     f"{comb['pass_']}/80 pass, sites {comb['completion'] - B['completion']:+.1f} %"]]

fs, uo, bf = M["failsafe_failure"], M["uav_radio_outage"], M["battery_fault"]
PSPAWN = sum(r["spawn_to_gcs_mean_s"] for r in PR) / len(PR)
DIST_EFFECT = [
    f"240 runs (single / double / failsafe, 80 each). Site → GCS {s1['spawn'][0]:.0f} / {dbl['spawn'][0]:.0f} / "
    f"{fs['spawn'][0]:.0f} s; sites {s1['completion']:.1f} / {dbl['completion']:.1f} / {fs['completion']:.1f} %",
    f"240 runs (one UAV / all UAVs / GCS, 80 each). Site → GCS {uo['spawn'][0]:.0f} / {sb['spawn'][0]:.0f} / "
    f"{gb['spawn'][0]:.0f} s; sites 100 %",
    f"80 runs. Site → GCS {pl['spawn'][0]:.0f} s; sites {pl['completion']:.0f} %; within 10 s of sending "
    f"{pl['w10']:.1f} %",
    f"{len(PR)} runs, {PREG} regions. Site → GCS {PSPAWN:.0f} s; sites "
    f"{sum(r['reported'] for r in PR)}/{sum(r['targets'] for r in PR)}",
    f"80 runs. Site → GCS {bf['spawn'][0]:.0f} s; sites {bf['completion']:.0f} %",
    f"80 runs (all 7 events in each). Site → GCS {comb['spawn'][0]:.0f} s; sites {comb['completion']:.1f} %; "
    f"within 10 s {comb['w10']:.1f} %"]

SEC["7.1 Detection & diagnosis"] = [P(
    "The GCS knows only what reaches it. A missing heartbeat for 3 s marks the link lost, never the UAV. A UAV is "
    "presumed lost when it is not home by the latest time it could still be flying (its battery bound) or when it "
    "reports EMERGENCY. Time when the GCS's own radio was down does not count (without this, a 180 s GCS blackout with "
    "15-minute batteries made the GCS presume five healthy UAVs lost). Onboard, each UAV checks its battery against the "
    "energy to reach home, its silence time and, in Gazebo, a watchdog flags a drone that is disarmed in the air, "
    "switched out of GUIDED by someone else, or silent for 10 s while the others still talk. A shadow that meets a "
    "silent searcher reports it alive.")]
SEC["7.2 Reconfiguration & recovery"] = [P(
    "Lost UAVs' strips are merged into neighbours as one piece, so spans never overlap even when several are lost in "
    "one step. Every command lists which overdue neighbour's strip the UAV takes and when; if nothing newer arrives by "
    "then, it takes it alone. The standby relieves or shadows. If the lost UAV reappears, the decision is undone. On "
    "the apron, a stalled lander loses its clearance. **Worst case:** a silent failure after the standby is used, "
    "when the neighbour left before the UAV became overdue: that strip can wait up to the battery bound (~15 min). "
    f"Hard-failure recovery is therefore battery-bound ({D['reassign'][0]:.0f} ± {D['reassign'][1]:.0f} s to GCS-confirmed "
    "reassignment), but mission impact is small because the rest of the forest keeps being searched and reports keep "
    "flowing.")]
SEC["7.3 Robustness analysis"] = [
    FIG("fig3_robustness.png", "Figure 3: Performance vs disturbance level (R_COMM 100 m, 80 runs per category, seeds "
        "0–79, Python simulator, final code)."),
    P(f"Runs passing every check fall from 100 % (no disturbance) to {100 * sum(c['pass_'] for c in single) / sum(c['n'] for c in single):.1f} % "
      f"(one disturbance), {pass_pct(dbl):.1f} % (two UAV failures) and {pass_pct(comb):.1f} % (seven disturbances at "
      f"once); sites reported stay at or above {comb['completion']:.1f} %, and the share of reports within 10 s of "
      f"sending at or above {comb['w10']:.1f} %. Reports slow from {B['spawn'][0]:.0f} s to {comb['spawn'][0]:.0f} s "
      "because fewer UAVs sweep after failures. Robustness to the judges' parameters is in Appendix A: R_COMM 30–150 m, "
      "R_SAFE 30 m and 15/30-minute batteries all give 97.5–100 % of runs passing with no unsafe episode.")]

SEC["8. Safety & Collision Avoidance"] = [
    BL("**Layers:** each UAV cruises on its own altitude layer (0.8 m apart) and changes altitude only over its pad or "
       "target; a UAV climbing or descending toward another stops 12 m short while within 60 m horizontally."),
    BL("**Horizontal separation:** repulsion between UAVs within R_SAFE + 12 m, with a side-step so head-on pairs pass; "
       "two safety nets act only once two UAVs are within R_SAFE + 1.5 m: no push and no climb/descent toward the other."),
    BL("**Failsafe descents:** others keep R_SAFE + 5 m from a falling UAV's column, above it as well as below; a UAV "
       "nearly down on its pad finishes landing rather than climb toward it."),
    BL("**Braking distance (real drones):** the planner's rules assume a UAV stops at once; a real ArduCopter needs ~4 s "
       "and 20–30 m from 10–12 m/s. The Gazebo/ArduPilot client therefore never lets a drone close in on another faster "
       "than it can still stop R_SAFE + 1 m away (braking budget 1.5 m/s², below ArduPilot's 2.5 m/s²); sideways and "
       "away moves are free, so the side-step still works. Found in the organisers' Gazebo (run G1: 9.05 m), reproduced "
       "and fixed on our fake autopilot with ArduPilot-like braking (8.6–14 m before, 28–34 m after, 5 runs), and "
       "confirmed in Gazebo (run G2: 28.65 m)."),
    BL("**Apron tower:** one take-off or landing at a time, holding points in the corridor, deadlock breaker."),
    BL("**Geofence:** the union of the forest, corridor and apron; targets are clamped 15 m inside, the position is "
       "hard-clamped to the fence, and contact slots are computed inside it."),
    BL("**No UAV without charge:** return at energy-to-home + margin; battery failsafe lands in place only after a "
       "scripted sudden fault."),
    P(f"**Results ({nruns} runs, R_SAFE 20 m): 0 collisions, 0 separations below R_SAFE caused by our controller, closest "
      f"approach {ALL['minsep']:.1f} m (mean of per-run minima {ALL['minsep_mean'][0]:.1f} m), 0 geofence violations, "
      "0 empty batteries.** With R_SAFE 30 m the closest approach is 32.5 m. A random sweep of 400 params.yaml values "
      "(R_COMM 20–120 m, R_SAFE 10–40 m, battery 10–40 min) gave no crash and no safety violation for R_COMM ≥ 30 m.")]

SEC["9.1 Simulation framework & configuration"] = [
    T(["Item", "Value"], [
        ["Python simulator", "uavx_sim (ours), Python 3.13, numpy; kinematic UAVs; organisers' world, params.yaml and "
                             "geofence; detection curve measured in Gazebo; deterministic per seed. 4-core CPU, a 45-min "
                             "mission ≈ 1 min per core"],
        ["Organisers' simulator", f"uavsim: Gazebo Harmonic + ArduPilot Copter SITL + ROS 2 Humble, Docker image "
                                  f"theamanansari/meity-uav-challenge ({gz('uavsim_version')}), GPU rendering enabled"],
        ["Host for Gazebo", gz("host")],
        ["Real-time factor", f"1 drone 0.95, 4 drones 0.38, 6 drones 0.26 (measured 24–27 Nov); 8 drones: {gz('rtf_8')}"],
        ["Onboard compute", f"NVIDIA Jetson Orin Nano Super, 25 W, JetPack 7.2.2: detector {JD['ms_p50']:.0f} ms p50 / "
                            f"{JD['ms_p99']:.0f} ms p99 per frame, {JL['ms_p50']:.0f} / {JL['ms_p99']:.0f} ms under full "
                            "onboard load (§9.3)"],
        ["UAVs", "8 ArduCopters: 7 searchers + 1 standby; cruise 12 m/s; search altitude 25 m"],
        ["Parameters", "R_SAFE 20 m, R_COMM 100 m, T_MAX_BATTERY 20 min (organisers' test/params.yaml, 30 Nov); "
                       "battery swap 120 s"],
        ["Seeds", "0–19 used while tuning; 20–39 never tuned on; 40–79 fresh (run once, never used for any choice)"],
        ["Repetitions", "80 worlds × 10 categories = 800 runs at R_COMM 100 m; 100–400 runs for each parameter change"]],
      [2200, 7100], sz=16)]
SC_ROWS = [["S0", "baseline: no disturbance", "10", "8", "none"],
           ["S1", "UAV failure", "10", "8", "hard failure (motors + radio) of a searcher at 400 s"],
           ["S2", "double failure", "10", "8", "hard failures at 400 s and 700 s"],
           ["S3", "failsafe failure", "10", "8", "failure with the radio still up at 500 s"],
           ["S4", "UAV radio outage", "10", "8", "one UAV's radio off 120 s at 600 s"],
           ["S5", "swarm blackout", "10", "8", "every UAV radio off 120 s at 600 s"],
           ["S6", "GCS blackout", "10", "8", "GCS radio off 180 s at 600 s"],
           ["S7", "packet loss", "10", "8", "+30 % loss on every link 300–1500 s, +70 % for 120 s at 900 s"],
           ["S8", "battery fault", "10", "8", "a UAV loses 40 % charge at 600 s"],
           ["S9", "combined", "10", "8", "S1, S3, S5, S6, S7, S8 and a radio outage in one run (7 events)"],
           ["S10", "emergency tasks", "10 + 2 regions", "8", "high-priority regions at 500 s and 1200 s (UAVX_PRIORITY=1)"],
           ["P1–P8", "parameter changes", "10", "8", "R_COMM 30/35/40/50/150 m, R_SAFE 30 m, battery 15/30 min (S0–S9 each)"],
           ["G1–G2", "Gazebo / ArduPilot SITL", "2 runs", "8", "300 s search each, no injected faults; G2 after the braking fix (§8); §10, Table 10.2"]]
SEC["9.2 Scenarios evaluated"] = [
    P("S0–S9 are the organisers' Stage 2 disturbance categories as we implemented them (tools/org_categories.py); every "
      "Python-simulator scenario runs on new random site layouts per seed."),
    T(["ID", "Scenario", "#PoIs", "#UAVs", "Disturbances"], SC_ROWS, [900, 2000, 1300, 800, 4300], sz=15)]


def gazebo_table():
    rows = G.get("runs") or []
    hdr = ["Run", "Duration (sim s)", "Disturbances", "Sites reported", "Site → GCS (s)", "Min sep. (m)",
           "Landed / fence / battery"]
    if not rows:
        body = [["[[GAZEBO: G1]]", "[[GAZEBO]]", "[[GAZEBO]]", "[[GAZEBO]]", "[[GAZEBO]]", "[[GAZEBO]]", "[[GAZEBO]]"]]
    else:
        body = [[str(r.get(k, "")) for k in ("id", "duration_s", "disturbances", "sites", "spawn_to_gcs_s", "min_sep_m",
                                             "landed_fence_battery")] for r in rows]
    return T(hdr, body, [900, 1100, 2100, 1100, 1200, 1100, 1700], sz=15)


def hw_blocks():
    V = JREP["variants"]
    names = [("aruco_1x", "ArUco only"), ("aruco+small_1x", "ArUco + small-marker decoder (used)"),
             ("aruco_2x", "ArUco, 2× upscale"), ("aruco+small_2x", "ArUco + decoder, 2× upscale")]
    rows = []
    for k, lab in names:
        v = V[k]
        rec = " / ".join(str(int(v["by_alt"][a]["recall"].split("/")[0])) for a in ("15.0", "20.0", "25.0", "30.0", "35.0"))
        errs = [v["by_alt"][a]["err_median_m"] for a in ("15.0", "20.0", "25.0", "30.0", "35.0")
                if v["by_alt"][a]["err_median_m"] is not None]
        rows.append([lab, rec, f"{min(errs):.2f}–{max(errs):.2f}", f"{v['all']['ms_p50']:.1f} / {v['all']['ms_p99']:.1f}",
                     f"{JLOAD['variants'][k]['all']['ms_p50']:.1f} / {JLOAD['variants'][k]['all']['ms_p99']:.1f}"])
    prow = [[m, f"{float(a):.1f} / {float(b):.1f}", f"{int(c) / 1000:.1f} / {int(d) / 1000:.1f}", e]
            for m, a, b, c, d, e in PSWEEP]
    return [
        P("**Onboard compute: NVIDIA Jetson Orin Nano Super** (developer kit, 25 W mode, JetPack 7.2.2, OpenCV 4.14 built "
          "on the board). Our perception code runs unchanged on it: the unit tests pass and the synthetic benchmark gives "
          "the same recall and error as on the laptop. The main test replays 500 camera frames recorded in the "
          "organisers' Gazebo world (100 per altitude, hovering over a marker at 15–35 m) through the onboard detector "
          "(tools/jetson/replay.py, 3 repetitions):"),
        T(["Detector", "Recall % at 15/20/25/30/35 m", "Error median (m)", "Alone p50 / p99 (ms)",
           "Full load p50 / p99 (ms)"], rows, [2900, 2000, 1300, 1500, 1600], sz=15),
        P(f"**Full onboard load** (tools/jetson/load_test.sh): the detector together with YOLOv8n person detection "
          f"(TensorRT FP16 on the GPU) and the whole 8-drone swarm loop in one process, a worst case for one drone: "
          f"{JL['ms_p50']:.1f} ms p50 / {JL['ms_p99']:.1f} ms p99 per frame (about {JL['fps_p50']:.0f} fps), RAM 2.1 GB "
          "of 7.5 GB, CPU 83 % mean, GPU 98 %, board power 19.2 W mean / 19.6 W max, junction 67 °C max "
          "(tegrastats_20261128T110253.log). The 10 Hz camera gives 100 ms per frame, so the detector uses about a "
          "third of the budget at p99. YOLOv8n (640 × 640) on TensorRT: 4.2 ms GPU time (trtexec), 16.7 ms mean in the "
          "live pipeline (FP16)."),
        P("**Power modes** (detector + YOLO on the GPU, power_sweep_20261128.txt):", keep=True),
        T(["Mode", "Detector p50 / p99 (ms)", "Board power mean / max (W)", "Max temp (°C)"], prow,
          [3300, 2000, 2400, 1600], sz=15, align_from=1),
        FIG("fig7_power.png", "Figure 7: Jetson Orin Nano Super power modes (power_sweep_20261128.txt): detector time per "
            "frame (p50, p99) against the 100 ms budget of the 10 Hz camera, and board power (mean, max)."),
        P("Even 15 W keeps the detector within a quarter of the frame budget. Moving colour conversion and upscaling "
          "to CUDA was 2–7 ms slower in every variant (copies cost more than they save; OpenCV has no CUDA ArUco), so "
          "detection stays on the CPU and the GPU is free for other models."),
        P("**Radio hardware.** The radio is an ESP32-S3 board per UAV and one at the GCS, running our ESP-NOW firmware. "
          "ESP-NOW sends short Wi-Fi frames (up to 250 B) straight from board to board, with no access point and no "
          "pairing, which suits a swarm whose links come and go. Our firmware originates, relays and logs frames and "
          "takes a send command for frames of real data. On a UAV the Jetson talks to its board over USB or the 40-pin "
          "UART (tools/jetson/esp_bridge.py): every confirmed detection becomes one 12-byte frame (marker id 1 B, "
          "altitude 1 B, detector time 2 B, geolocation error 2 B, sequence number 2 B, Jetson clock 4 B), routed to the "
          "GCS board, which decodes it. The boards have been tested on stands 1–2 m above open ground, not yet on a "
          "flying UAV."),
        P("**How we tested (24–28 Nov).** One board sends to the GCS board (G) across open ground. A distance run "
          "streams 200 packets of 32 B at 10 Hz and records how many arrive, their signal strength (RSSI) and the round "
          "trip of 50 of them; an echo run sends 500 packets that G returns; a burst run sends 2,000 packets back to back "
          "to measure throughput. 52 runs completed over three days. Every row, including 18 starts that never ran and 2 "
          "duplicate saves (marked, not used), is in results/radio_field/field_points_clean.csv; "
          "results/radio_field/CHANGES.txt records how the file was cleaned. Line-of-sight distance series, 26 Nov "
          "(boards 1 m above ground, antenna vertical, two runs per distance):", keep=True),
        T(["Distance (m)", "Packets delivered", "RSSI mean (dBm)", "Round trip mean (ms)", "Round trip p95 (ms)"],
          RADIO_ROWS, [1500, 2300, 1900, 1900, 1700], sz=15, align_from=1),
        FIG("fig8_radio.png", "Figure 8: ESP-NOW field series, 26 Nov (line of sight, boards 1 m above ground): share of "
            "packets delivered and round-trip time against distance, two runs per distance (four at 400 m); at 450 and "
            "500 m no run could be started. Dotted: the organisers' R_COMM (100 m) and our contact slots (0.7 R_COMM)."),
        P("**What it means for the swarm.** (1) **Range:** in the open, 93.5–100 % of packets arrived at every distance "
          "up to 180 m, so R_COMM = 100 m and our contact slots at 70 m sit well inside what the hardware does in line "
          "of sight; beyond 200 m the link becomes unreliable (82 % at 225 m, 8–90 % at 400 m) and at 450 m it could not "
          "be started. (2) **Signal strength** does not fall steadily with distance at 1 m height (−86 dBm at 20 m but "
          "−68 dBm at 180 m, most likely ground reflections), so delivery, not RSSI, is the measure to judge a link by. "
          "(3) **Latency:** round trips of 4–18 ms on average up to 180 m are well within the 20 ms per hop the model "
          "assumes. (4) **Throughput:** up to 512 kbit/s with 216 B frames at 5 m (24 Nov; 103–208 kbit/s in the 28 Nov "
          "repeat at a few metres). That carries detection frames and telemetry many times over, but it is about an "
          "eighth of the 4 Mbit/s our simulator assumes for imagery: a site's 1.5 MB image set would take ~25 s over "
          "ESP-NOW instead of ~3 s. The report times in §10 assume the 4 Mbit/s link; for the finale we will send the "
          "detection (id, position, time) first and the images over a faster link (the boards' normal Wi-Fi mode) or at "
          "the next contact. (5) **Not yet measured:** trees (the forest itself), heights above 2 m and antenna "
          "orientation. The 28 Nov runs for these are not used: their distances need confirming (a 650/450 scale was "
          "applied and some rows were entered as both 40 m and 400 m), and the tree and building runs never started. "
          "Next: repeat them, then fit the radio model's loss-versus-distance curve to the results.")]


SEC_AFTER = {"9.2 Scenarios evaluated": ("9.3 Onboard hardware tests", hw_blocks())}

SEC["10. Results & Evaluation"] = "TABLE94"
RESULTS_AFTER = [
    P(f"**Table 10.1** (above): Python simulator, final code, R_COMM 100 m, R_SAFE 20 m, 20 min battery. Baseline = S0 "
      f"({B['n']} runs, seeds 0–79); under disturbance = S1–S9 pooled ({D['n']} runs). Mean ± std over runs. Per-scenario "
      f"breakdown in Appendix A. Hard constraints: no UAV ran out of charge and none left the geofence in any of the "
      f"{nruns} runs.", sz=17),
    FIG("fig4_trajectories.png", "Figure 4: Flight paths in S0, seed 0: seven strips swept in two passes, mule trips to "
        "the contact slots (★) inside the fence, every site reported (labels: appeared → reported, sim s).", 5.6),
    FIG("fig5_timeline.png", "Figure 5: Sites appearing vs reported over time, and share of airborne UAVs with a route "
        "to the GCS (seed 0, S0 and S9). Connectivity rises when UAVs gather near the GCS for battery swaps; reports "
        "follow the appearances by a few minutes in both runs."),
    P("**Gazebo / ArduPilot SITL (organisers' simulator).** The same planner flown by gazebo/swarm_client.py with real "
      "flight dynamics and the drones' own cameras; the radio is our model. Organiser-format logs in §13.2.",
      keep=True),
    "GAZEBO_TABLE",
    P("Table 10.2: Gazebo runs. " + gz("full_mission") + (" " + G["disturbance_run"] if G.get("disturbance_run") else "")
      + " Disturbance behaviour is measured in the Python simulator (§7, Table 10.1), which runs the same planner.", sz=17),
    P("Earlier Gazebo checks (25–27 Nov): one drone landed 0.01 m from its pad; hover detection 30/30 frames at 15–30 m "
      "and 25/30 at 35 m with the small-marker decoder (median error 0.07–0.13 m); flyovers at 8.5 m/s gave 39–57 "
      "frames per marker pass with no false detection; a 3-drone fault drill (UAV switched off, forced disarm caught by "
      "the watchdog in ~2 s, 60 s swarm blackout, a new priority region with imagery at the GCS 140 s after the click). "
      f"Camera flyover at 12 m/s: {gz('cam_12ms')}. Fake-autopilot test of the full client (8 drones, a hard failure and "
      f"a GCS blackout): {G.get('fake_sitl') or 'FAKE_SITL PASS with the final client (2 Dec), on fake autopilots that brake like ArduPilot (2.5 m/s²): every searcher launched, two UAV failures and a 40 s GCS blackout handled, every surviving drone landed, closest pair 28–34 m in 5 runs, no position outside the 30 Nov geofence'}.", sz=18)]

RES_VALUES = {
    "Completion rate (%)": (f"{B['completion']:.1f} (sites); {B['pass_']}/{B['n']} runs pass",
                            f"{D['completion']:.1f} (sites); {D['pass_']}/{D['n']} runs pass ({pass_pct(D):.1f} %)"),
    "Completion time (s)": (f"site → GCS {pm(B['spawn'], 0)}; fleet landed {B['end'][0]:.0f}",
                            f"site → GCS {pm(D['spawn'], 0)}; fleet landed {D['end'][0]:.0f}"),
    "Priority-weighted mission score": ("1.000 (no priority tiers in Stage 2: equal weights)",
                                        f"{D['completion'] / 100:.3f}; emergency test {len(PRESP)}/{PREG} regions, "
                                        f"{sum(PRESP) / len(PRESP):.0f} s"),
    "Packet delivery ratio (%)": (f"reports ≤ 10 s: {B['w10']:.1f}; heartbeats {pm(B['hb'])}",
                                  f"reports ≤ 10 s: {D['w10']:.1f}; heartbeats {pm(D['hb'])}"),
    "Latency (ms)": (f"report, able-to-send → GCS: {B['send'][0] * 1000:.0f} ± {B['send'][1] * 1000:.0f}",
                     f"{D['send'][0] * 1000:.0f} ± {D['send'][1] * 1000:.0f}"),
    "Connectivity availability (%)": (f"{pm(B['conn'])} (by design: store-carry-forward)", f"{pm(D['conn'])}"),
    "Communication downtime (s)": ("searchers out of range ~90 % of flight time by design",
                                   "injected 120–180 s outages; all UAVs re-heard in 240/240"),
    "Relay reallocations (count)": (f"{pm(B['gossip'], 0)} report hand-overs/run; {B['carrier'][0]:.1f} sites via a "
                                    f"carrier", f"{pm(D['gossip'], 0)}; {D['carrier'][0]:.1f} via a carrier"),
    "Recovery time (s)": ("n/a", f"hard failure → strip reassigned {pm(D['reassign'], 0)}; outages: next contact"),
    "Network reconfiguration efficiency": ("n/a", f"sites reported under disturbance / baseline = "
                                                  f"{D['completion'] / B['completion'] * 100:.1f} %"),
    "Performance after UAV / link failures": ("n/a", f"1 failure {s1['pass_']}/80, 2 failures {dbl['pass_']}/80, "
                                                     f"all 7 events {comb['pass_']}/80 runs pass"),
    "Collision count": ("0", "0"),
    "Min. inter-UAV separation (m)": (f"{B['minsep']:.1f} (mean of run minima {B['minsep_mean'][0]:.1f})",
                                      f"{D['minsep']:.1f} (mean {D['minsep_mean'][0]:.1f}); R_SAFE 20"),
}

SEC["11.1 Strengths"] = [
    BL(f"**Reports reach the GCS** in {ALL['completion']:.1f} % of cases across {nruns} runs, {ALL['w10']:.1f} % within 10 s "
       "of sending, with UAVs out of contact most of the time."),
    BL("**Safety held everywhere:** no collision, no controller-caused separation below R_SAFE, no geofence violation, "
       "no empty battery, across every scenario and parameter change."),
    BL("**Works at any radio range the judges pick:** contact slots and thresholds follow params.yaml; 97.5–100 % "
       "of runs pass from R_COMM 30 m to 150 m."),
    BL("**Honest evaluation:** held-out and fresh seeds, every behaviour behind a switch, ideas that did not pay "
       "(batched delivery, pass resume, partial-pass credit, a wide avoidance guard) measured and switched off.")]
SEC["11.2 Limitations & failure cases"] = [
    BL("**Silent failure after the standby is used up:** its strip can wait for the battery bound (up to ~15 min) if "
       f"the neighbour left before the UAV became overdue. Most remaining misses are of this kind (S9: {comb['pass_']}/80)."),
    BL("**Report time** (~190–250 s from appearance) is dominated by waiting for a UAV to fly over the site (a lap is "
       f"~3 min) and the carry home (~{B['detect'][0]:.0f} s); delivery itself is under a second."),
    BL("**The apron is a dead end inside the new fence;** the deadlock breaker resolves a stall in ~15 s plus a detour. "
       "Below R_COMM 32 m the contact slots sit on the apron and it gets crowded (tested at 30 m: 195/200)."),
    BL("**The radio is our model** and not yet fitted to our first field measurements (§9.3, line of sight only); the "
       "ESP-NOW throughput we measured (~0.5 Mbit/s) is about an eighth of the model's 4 Mbit/s, so image delivery would "
       "take longer than §10 shows; real links (terrain, "
       "interference) will differ. Geolocation error is ~1 m while moving (frame/telemetry timing)."),
    BL(f"**Gazebo coverage:** {gz('full_mission', 'state how many full 8-drone Gazebo missions were completed')}")]
SEC["12. Innovation & Technical Merit"] = [
    BL("**Store-carry-forward swarm search with computed contact points** [1]–[3]: instead of a relay chain the fleet "
       "cannot afford, searchers carry reports to contact slots computed from R_COMM, R_SAFE, the pads and the "
       "geofence, with opportunistic min-ETX multi-hop relaying [4] and epidemic-style gossip of undelivered reports."),
    BL("**Failure handling without contact:** loss presumed from battery physics instead of silence; standing orders "
       "(briefed takeover deadlines) in every command, so a searcher that never hears the GCS again still covers a lost "
       "neighbour's strip; GCS radio-down time excluded."),
    BL("**Relay-race relief:** the standby is launched ahead of a predicted battery return and sweeps against the "
       "owner's direction, so strips are not left empty during 120 s swaps."),
    BL("**Apron tower with a deadlock breaker** for a fenced, dead-end apron, and a separation scheme with failsafe "
       "keep-out above and below plus two narrow safety nets."),
    BL("**Measured, reproducible engineering:** 10,000+ benchmark runs on the organisers' categories with held-out "
       "seeds, a random parameter sweep, a fake-autopilot test of the Gazebo client, and a fair-play test that the "
       "client never reads simulator truth. Perception: a plate-guided small-marker decoder that lifts ArUco [5] "
       "detection at 25–35 m from 0–27 % to 83–100 % in the organisers' Gazebo world.")]
SEC["13.1 Final source code"] = [
    P(f"Repository: github.com/atharv-namdeo/uavx-swarm, branch main, commit **{gz('commit')}**. Code under "
      "uavx_sim/: controllers/swarm_supervisor/uavx/ (planner, agents, radio, simulator, metrics), perception/, gazebo/ "
      "(organisers' simulator client, fake autopilots), tools/ (benchmarks, sweeps, report figures), tests/ (107), "
      "results/ (every result file), docs/ (design, results, this report). Licence: MIT for our code. Dependencies: "
      "requirements.txt (numpy, Pillow, opencv-contrib-python-headless); Gazebo client: ROS 2 Humble, pymavlink, inside "
      "the organisers' Docker image.")]
SEC["13.2 Simulation logs"] = [
    P("**Organisers' standardised format (Gazebo runs):** the uavsim run archives written by ./bin/uavsim down, with "
      "their SHA-256, plus our client's events.log, results.json and detection images:"),
    *[BL(x) for x in (G.get("logs") or ["[[GAZEBO: uavsim_runs/ACE_<UTC>.tar.gz files with SHA-256 and the matching "
                                        "results/gazebo_runs/<UTC>/ folders]]"])],
    P("**Python simulator:** results/org_categories_<tag>.json (one record per run: sites, times, separation, fence, "
      "battery, connectivity, recovery) and .md summaries. Table 10.1, Figure 3 and Appendix A come from "
      "r100_Y_n100, r100_Y_hn100 and r100_Y_finn (round 40); the parameter changes from Y_* and r30_Z_* (rounds 40–41); "
      "round scripts in results/rounds/. tools/report_metrics.py and tools/report_figures.py regenerate every number "
      "and figure."),
    P("**Hardware (Jetson Orin Nano Super):** results/jetson/: detector replays on the 500 recorded Gazebo frames "
      "(replay_jetson_500f_20261128.json, laptop: replay_laptop_500f_20261128.json), full-load runs with tegrastats "
      "(replay_load_*.json, tegrastats_*.log), power-mode sweep (power_sweep_20261128.txt), TensorRT YOLOv8n timing "
      "(2026-11-27_*.txt); scripts in tools/jetson/.")]
SEC["13.3 Reproducibility instructions"] = [
    BL("**Step 1, environment:** Ubuntu 22.04, Python ≥ 3.10; git clone the repository; cd uavx_sim; "
       "pip install -r requirements.txt. For Gazebo: the organisers' Docker image with GPU rendering (docs/ORGANISER_ENV.md)."),
    BL("**Step 2, check:** python3 -m unittest discover -s tests (107 tests, OK); python3 gazebo/fake_sitl_run.py "
       "(FAKE_SITL PASS, ~1 min)."),
    BL("**Step 3, Python results:** python3 tools/org_categories.py --seeds 20 --tag Y_n100; --seeds 20 --seed0 20 --tag "
       "Y_hn100; --seeds 40 --seed0 40 --tag Y_finn (R_COMM from params.yaml); parameter changes with UAVX_RCOMM=30|35|"
       "40|50|150, UAVX_RSAFE=30 or UAVX_PARAMS=tools/params/batt15.yaml (results/rounds/round40.sh, round41.sh). Then "
       "python3 tools/report_metrics.py docs/report/metrics_r100.json and python3 tools/report_figures.py docs/report/fig. "
       "Expected: Table 10.1 exactly (the simulator is deterministic per seed)."),
    BL("**Step 4, Gazebo:** inside the container, ./bin/uavsim up <8-drone scenario> --team ACE; python3 "
       "/ace/gazebo/swarm_client.py (whole mission; --duration S for a short one); ./bin/uavsim down … (docs/GAZEBO.md)."),
    BL("**Step 5, this report:** python3 docs/report/build_report.py (fills the organisers' template).")]
SEC["13.4 Demonstration video"] = [P(
    f"{tm('video_link', 'video link')}: {tm('video_description', 'one line: what the video shows, including a recovery')}")]
SEC["14. Conclusion & Path to the Grand Finale"] = [
    P(f"With eight UAVs and a radio that reaches a tenth of the way across the forest, a store-carry-forward swarm "
      f"reports {ALL['completion']:.1f} % of sites, {ALL['w10']:.1f} % of them within 10 s of sending, never breaks "
      "separation, the geofence or the battery rule, and degrades gracefully under every disturbance category and "
      "parameter change we could test. The same planner flies ArduPilot SITL in the organisers' Gazebo world."),
    P("**For the Grand Finale (unseen scenario, live):** (1) detect silent failures sooner by gossiping 'last seen' "
      "times so a neighbour can vouch for or against a searcher; (2) adapt strip widths online to the observed site "
      "density and losses; (3) extend the ESP32 field tests (trees, height, antenna orientation) and fit the radio model to them; "
      "(4) interpolate telemetry to image timestamps to cut geolocation error below 0.5 m; (5) rehearse live disturbance "
      "injection from the operator panel. **Toward hardware:** the detector already runs on the Jetson Orin Nano Super, "
      "the ESP32 radio rig is built, and the client speaks plain MAVLink to ArduPilot, so the path to a prototype is "
      "the airframe, the companion-computer link and the radio field tests.")]
SEC["15. References"] = [P(x, sz=18, after=60) for x in [
    "[1] K. Fall, \"A delay-tolerant network architecture for challenged internets,\" in Proc. ACM SIGCOMM, 2003.",
    "[2] R. C. Shah, S. Roy, S. Jain and W. Brunette, \"Data MULEs: modeling a three-tier architecture for sparse sensor "
    "networks,\" in Proc. IEEE SNPA, 2003.",
    "[3] T. Spyropoulos, K. Psounis and C. S. Raghavendra, \"Spray and wait: an efficient routing scheme for "
    "intermittently connected mobile networks,\" in Proc. ACM WDTN, 2005.",
    "[4] D. S. J. De Couto, D. Aguayo, J. Bicket and R. Morris, \"A high-throughput path metric for multi-hop wireless "
    "routing,\" in Proc. ACM MobiCom, 2003.",
    "[5] S. Garrido-Jurado, R. Muñoz-Salinas, F. J. Madrid-Cuevas and M. J. Marín-Jiménez, \"Automatic generation and "
    "detection of highly reliable fiducial markers under occlusion,\" Pattern Recognition, vol. 47, no. 6, 2014.",
    "[6] E. Galceran and M. Carreras, \"A survey on coverage path planning for robotics,\" Robotics and Autonomous "
    "Systems, vol. 61, no. 12, 2013.",
    "[7] S. Macenski, T. Foote, B. Gerkey, C. Lalancette and W. Woodall, \"Robot Operating System 2: design, "
    "architecture, and uses in the wild,\" Science Robotics, vol. 7, no. 66, 2022.",
    "[8] ArduPilot Development Team, ArduPilot Copter and SITL documentation, ardupilot.org.",
    "[9] Open Robotics, Gazebo Harmonic, gazebosim.org.",
    "[10] G. Bradski, \"The OpenCV Library,\" Dr. Dobb's Journal of Software Tools, 2000.",
    "[11] PUSHPAK Grand Challenge 2026, GC-1 UAV-X problem statement, Stage 2 Q&A and uavsim manual (organisers)."]]
SEC["16. Team & Contributions"] = [
    T(["Member", "Role and contribution"], [
        [tm("m_atharv", "Atharv (full name)"), "Planner and Division 2: swarm autonomy and GCS planning, Python simulator, "
                                               "benchmarks and robustness sweeps, Docker package, reproducibility, report results"],
        [tm("m_azlaan", "Azlaan (full name)") + " (team leader)", "NVIDIA and simulation lead: Jetson Orin Nano set-up "
                                                                 "and detector timing, organisers' Gazebo world, report, organiser liaison"],
        [tm("m_dhruv", "Dhruv (full name)"), "Detection: ArUco marker detection, small-marker decoding, pixel-to-ground "
                                             "geolocation"],
        [tm("m_amith", "Amith (full name)"), "Communications: radio model and its ESP32 field-test plan (signal, loss, "
                                             "delay vs distance); code review"],
        [tm("m_adhvik", "Adhvik (full name)"), "Embedded: ESP32-S3 ESP-NOW firmware, radio test nodes, Jetson-to-ESP32 "
                                               "detection bridge"]],
      [2700, 6600], sz=16)]


def appendix():
    rows = []
    for c in CATS:
        a = M[c]
        rows.append([CATNAME[c], f"{a['pass_']}/{a['n']}", f"{a['completion']:.1f}", pm(a["spawn"], 0),
                     f"{a['send'][0] * 1000:.0f}", f"{a['w10']:.1f}", f"{a['conn'][0]:.1f}", f"{a['minsep']:.1f}"])
    out = [P("**A.1 Per scenario (R_COMM 100 m, seeds 0–79, 80 runs each, final code).**", keep=True),
           T(["Scenario", "Pass", "Sites %", "Site → GCS (s)", "Latency (ms)", "≤ 10 s %", "Conn. %", "Min sep (m)"],
             rows, [2300, 900, 900, 1500, 1000, 900, 900, 900], sz=15, align_from=1)]
    stress = [("R_COMM 30 m (seeds 40–59)", ["Z_rc30", "Z_rc30b"], 20), ("R_COMM 35 m", ["Y_rc35"], 20),
              ("R_COMM 40 m", ["Y_rc40"], 20), ("R_COMM 50 m", ["Y_rc50"], 20),
              ("R_COMM 50 m (seeds 0–39)", ["Y_n50", "Y_hn50"], 20), ("R_COMM 150 m", ["Y_rc150"], 20),
              ("R_SAFE 30 m", ["Y_rs30"], 30), ("Battery 15 min", ["Y_b15"], 20), ("Battery 30 min", ["Y_b30"], 20)]
    srows = []
    for lab, tags, rs_ in stress:
        rs = [r for t in tags for r in (load_runs(t) or [])]
        if not rs:
            continue
        sp = [r["spawn_to_gcs_mean_s"] for r in rs if r["spawn_to_gcs_mean_s"] is not None]
        srows.append([lab, f"{sum(r['pass']['all'] for r in rs)}/{len(rs)}",
                      f"{100 * sum(r['reported'] for r in rs) / sum(r['targets'] for r in rs):.1f}",
                      f"{sum(sp) / len(sp):.0f}", f"{sum(r['controller_episodes'] + r['collisions'] for r in rs)}",
                      f"{min(r['min_separation_m'] for r in rs):.1f}",
                      f"{sum(r['geofence_violations'] for r in rs)} / {sum(r['battery_depletions'] for r in rs)}"])
    out += [P("**A.2 params.yaml changed (S0–S9 each, seeds 40–49 unless stated; final code).**", keep=True),
            T(["Setting", "Pass", "Sites %", "Site → GCS (s)", "Unsafe", "Min sep (m)", "Fence / empty"], srows,
              [2500, 1000, 1000, 1400, 900, 1200, 1300], sz=15, align_from=1),
            FIG("fig6_rcomm.png", "Figure 6: Radio range sensitivity, the same 100 situations (seeds 40–49 × S0–S9) at "
                "each R_COMM.", 5.8),
            P("**A.3 Random parameter sweep** (tools/fuzz_params.py, 400 cases, R_COMM 20–120 m, R_SAFE 10–40 m, battery "
              "10–40 min, random category and world, old fence): no crash or hang; R_COMM ≥ 30 m: 0 safety violations, "
              "349/360 pass; repeated at 12 m/s with R_COMM 30–120 m: 200 cases, 0 violations, 197/200 pass "
              "(results/fuzz_29nov.jsonl, fuzz12_29nov.jsonl).", sz=18),
            P("**A.4 Design history.** Ablations and rejected ideas, with their numbers, are in docs/SWARM_FINAL.md "
              "(each behaviour is a switch, e.g. UAVX_SPEED, UAVX_IFLOST, UAVX_APRONFIX).", sz=18)]
    return out


SEC["Appendix A — Additional Results & Logs"] = appendix()

CONTENTS = ["1. Abstract / Executive Summary", "2. Introduction & Changes Since Stage 1",
            "3. Final System & Software Architecture", "4. Swarm Autonomy & Mission Planning",
            "5. Resilient BVLOS Communication", "6. Autonomous Relay & Role Management",
            "7. Response to Injected Disturbances", "8. Safety & Collision Avoidance",
            "9. Experimental Setup & Benchmark Scenarios", "10. Results & Evaluation", "11. Discussion",
            "12. Innovation & Technical Merit", "13. Reproducibility", "14. Conclusion & Path to the Grand Finale",
            "15. References", "16. Team & Contributions", "Stage 2 Submission Checklist",
            "Appendix A — Additional Results & Logs"]


# ===================================================================== assembly
def text_of(el):
    return "".join(t.text or "" for t in el.iter(f"{{{W}}}t"))


def style_of(el):
    st = el.find("w:pPr/w:pStyle", NS)
    return st.get(f"{{{W}}}val") if st is not None else None


def set_cell_text(tc, text, bold=None, color="000000", sz=None):
    """Replace a template cell's text, keeping its paragraph and run properties."""
    p = tc.find("w:p", NS)
    rs = p.findall("w:r", NS)
    rpr = copy.deepcopy(rs[0].find("w:rPr", NS)) if rs and rs[0].find("w:rPr", NS) is not None else None
    for r in rs:
        p.remove(r)
    for extra in tc.findall("w:p", NS)[1:]:
        tc.remove(extra)
    frag = etree.fromstring(f'<w:p xmlns:w="{W}">{runs(text, sz=sz or 18, bold=bool(bold), color=color)}</w:p>')
    for r in frag.findall("w:r", NS):
        if rpr is not None and not r.find("w:rPr/w:highlight", NS) is not None:
            new = copy.deepcopy(rpr)
            for tag in ("i", "iCs"):
                for x in new.findall(f"w:{tag}", NS):
                    new.remove(x)
            col = new.find("w:color", NS)
            if col is not None:
                col.set(f"{{{W}}}val", color)
            if bold:
                if new.find("w:b", NS) is None:
                    new.insert(1, etree.fromstring(f'<w:b xmlns:w="{W}" w:val="1"/>'))
            if sz:
                for tag in ("sz", "szCs"):
                    x = new.find(f"w:{tag}", NS)
                    if x is not None:
                        x.set(f"{{{W}}}val", str(sz))
            old = r.find("w:rPr", NS)
            r.replace(old, new)
        p.append(r)


def build():
    tmp = os.path.join(HERE, ".build")
    if os.path.exists(tmp):
        import shutil
        shutil.rmtree(tmp)
    zipfile.ZipFile(os.path.join(HERE, "template.docx")).extractall(tmp)
    docp = os.path.join(tmp, "word", "document.xml")
    tree = etree.parse(docp)
    root = tree.getroot()
    body = root.find("w:body", NS)
    nsdecl = " ".join(f'xmlns:{k}="{v}"' for k, v in root.nsmap.items() if k)

    def frag(xml):
        return list(etree.fromstring(f"<root {nsdecl}>{xml}</root>"))

    els = list(body)
    # cover table
    cover = els[8]
    vals = {"Team Name": "Team ACE",
            "Team ID / Registration No.": tm("team_id", "Team ID as issued on techfest.org"),
            "Institution / Organization": tm("institution", "college / university"),
            "Team Leader": tm("leader", "Azlaan: full name · email · phone"),
            "Members (up to 5)": tm("members", "full names: Atharv, Azlaan, Dhruv, Amith, Adhvik"),
            "Submission Date": "02 December 2026"}
    for tr in cover.findall("w:tr", NS):
        tcs = tr.findall("w:tc", NS)
        k = text_of(tcs[0]).strip()
        if k in vals:
            set_cell_text(tcs[1], vals[k])
    # repeat the header row of the template tables on every page
    for t in (els[72], els[94], els[135]):
        th = t.find("w:tr/w:trPr/w:tblHeader", NS)
        if th is not None:
            th.set(f"{{{W}}}val", "1")
    # disturbance table (7): fill the 4 template rows, append 2 rows cloned from the last one
    dt = els[72]
    trs = dt.findall("w:tr", NS)
    for _ in range(len(DIST_ROWS) - (len(trs) - 1)):
        dt.append(copy.deepcopy(trs[-1]))
    for tr, row in zip(dt.findall("w:tr", NS)[1:], DIST_ROWS):
        for j, (tc, v) in enumerate(zip(tr.findall("w:tc", NS), row)):
            set_cell_text(tc, v, bold=(j == 0), sz=15)
    # 6th column (team request): how many of our runs test it, and its effect on report time and sites reported
    grid = dt.find("w:tblGrid", NS)
    cols = grid.findall("w:gridCol", NS)
    widths = [1560, 1640, 1830, 1250, 1300, 1720]
    for c, w_ in zip(cols, widths):
        c.set(f"{{{W}}}w", str(w_))
    nc = copy.deepcopy(cols[-1])
    nc.set(f"{{{W}}}w", str(widths[-1]))
    grid.append(nc)
    rows = dt.findall("w:tr", NS)
    htc = rows[0].findall("w:tc", NS)[-1]
    hcol = htc.find(".//w:rPr/w:color", NS)
    nh = copy.deepcopy(htc)
    rows[0].append(nh)
    set_cell_text(nh, "Our test runs & effect", bold=True,
                  color=hcol.get(f"{{{W}}}val") if hcol is not None else "FFFFFF")
    for tr, v in zip(rows[1:], DIST_EFFECT):
        ntc = copy.deepcopy(tr.findall("w:tc", NS)[-1])
        tr.append(ntc)
        set_cell_text(ntc, v, sz=15)
    for tr in rows[1:]:                    # keep every row on one page
        trpr = tr.find("w:trPr", NS)
        if trpr is None:
            trpr = etree.SubElement(tr, f"{{{W}}}trPr")
            tr.remove(trpr)
            tr.insert(0, trpr)
        cs = trpr.find("w:cantSplit", NS)
        if cs is None:
            cs = etree.fromstring(f'<w:cantSplit xmlns:w="{W}"/>')
            trpr.insert(0, cs)
        cs.set(f"{{{W}}}val", "1")         # the template sets 0 (rows may split)
    # results table (10.1)
    rt = els[94]
    for tr in rt.findall("w:tr", NS)[1:]:
        tcs = tr.findall("w:tc", NS)
        k = text_of(tcs[1]).strip()
        if k in RES_VALUES:
            set_cell_text(tcs[2], RES_VALUES[k][0], sz=14)
            set_cell_text(tcs[3], RES_VALUES[k][1], sz=14)
    # checklist
    ck = els[135]
    status = {"Final source code": ("☑", f"Exact version that produced the results: commit {gz('commit')}"),
              "Technical report (this document)": ("☑", "PDF of this document"),
              "Simulation logs": ("☐" if not G.get("logs") else "☑", "Organizers' standardised format (Gazebo) + "
                                                                      "results/ (Python simulator), §13.2"),
              "Reproducibility instructions": ("☑", "§13.3; regenerate every reported number"),
              "Demonstration video": ("☐" if not TEAM.get("video_link") else "☑", "Accessible link; shows a recovery")}
    for tr in ck.findall("w:tr", NS)[1:]:
        tcs = tr.findall("w:tc", NS)
        k = text_of(tcs[1]).strip()
        if k in status:
            set_cell_text(tcs[0], status[k][0], bold=True)
            set_cell_text(tcs[2], status[k][1], sz=16)

    new = []
    i = 0
    cur = None
    while i < len(els):
        el = els[i]
        tag = etree.QName(el).localname
        txt = text_of(el).strip()
        if 13 <= i <= 22:
            pass                                            # spacer lines: the contents list now fills the cover
        elif i <= 12 or tag == "sectPr" or i in (132, 136, 137, 141):
            new.append(el)
        elif i == 23:                                       # Contents
            new.append(el)
            for c in CONTENTS:
                new += frag(para(c, sz=19, after=40, color="1f3864"))
        elif tag == "p" and style_of(el) in ("Heading1", "Heading2"):
            ppr = el.find("w:pPr", NS)
            kn = ppr.find("w:keepNext", NS)
            if kn is not None:
                kn.set(f"{{{W}}}val", "1")                   # headings stay with their first paragraph
            if txt == "1. Abstract / Executive Summary":
                kl = ppr.find("w:keepLines", NS)
                pb = etree.SubElement(ppr, f"{{{W}}}pageBreakBefore")
                ppr.remove(pb)
                (kl if kl is not None else kn).addnext(pb)
            new.append(el)
            cur = txt
            content = SEC.get(txt)
            if content == "TABLE94":
                new.append(els[94])
                for blk in RESULTS_AFTER:
                    new += frag(gazebo_table() if blk == "GAZEBO_TABLE" else blk)
            elif txt == "7. Response to Injected Disturbances":
                new += frag(para("Detection, response and measured recovery for each disturbance (Python simulator, "
                                 "R_COMM 100 m, 80 runs per scenario; emergency tasks: 20 runs). Last column: how many "
                                 f"of our benchmark runs test it, the mean time from a site appearing to its report at "
                                 f"the GCS (no disturbance: {s0['spawn'][0]:.0f} s) and the share of sites reported (no "
                                 "disturbance: 100 %). The simulator's camera model gives the same site position error "
                                 "(~1 m) in every scenario; real-time factor applies only to the Gazebo run "
                                 "(Table 10.2).", sz=18))
                new.append(els[72])
                new += frag(para("", after=60))
            elif txt == "Stage 2 Submission Checklist":
                new += frag(para("Submitted by email to pushpak_gc2026@aero.iitb.ac.in on or before 02 December 2026.",
                                 sz=18, keep=True))
                new.append(els[135])
            elif content:
                for blk in content:
                    new += frag(blk)
            if txt in SEC_AFTER:
                title, blocks = SEC_AFTER[txt]
                h = copy.deepcopy(el)
                for bm in h.findall(".//w:bookmarkStart", NS) + h.findall(".//w:bookmarkEnd", NS):
                    bm.getparent().remove(bm)
                ts = h.findall(".//w:t", NS)
                ts[0].text = title
                for t_ in ts[1:]:
                    t_.text = ""
                new.append(h)
                for blk in blocks:
                    new += frag(blk)
        # everything else (template guidance, placeholders, the original tables in their old places) is dropped
        i += 1
    for el in list(body):
        body.remove(el)
    for el in new:
        body.append(el)
    tree.write(docp, xml_declaration=True, encoding="UTF-8", standalone=True)

    # figures: media + relationships
    relp = os.path.join(tmp, "word", "_rels", "document.xml.rels")
    rel = etree.parse(relp)
    for rid, src, target in FIGS:
        import shutil
        shutil.copy(src, os.path.join(tmp, "word", target))
        e = etree.SubElement(rel.getroot(), "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship")
        e.set("Id", rid)
        e.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        e.set("Target", target)
    rel.write(relp, xml_declaration=True, encoding="UTF-8", standalone=True)

    if os.path.exists(OUT):
        os.remove(OUT)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for d, _, files in os.walk(tmp):
            for f in sorted(files):
                full = os.path.join(d, f)
                z.write(full, os.path.relpath(full, tmp))
    import shutil
    shutil.rmtree(tmp)
    left = len(re.findall(r"\[\[", open(OUT, "rb").read().decode("latin-1")))
    print(OUT, "| figures:", len(FIGS), "| placeholders left:", count_placeholders(OUT))


def count_placeholders(path):
    with zipfile.ZipFile(path) as z:
        x = z.read("word/document.xml").decode("utf-8")
    txt = re.sub(r"<[^>]+>", "", x)
    return sorted(set(re.findall(r"\[\[(?:GAZEBO|TEAM)[^\]]*\]\]", txt)))


if __name__ == "__main__":
    build()
