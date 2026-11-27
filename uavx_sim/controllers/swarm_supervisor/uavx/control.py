"""Operator control panel (Stage 2, Q32-Q35 of the 29 Oct technical Q&A).

The organisers asked for a central panel that, while the mission runs,
  * switches an individual UAV off, and
  * moves a communication bit-error slider between 0 and 1,
so the evaluator can disturb the swarm without restarting the simulation.

This panel is a tiny web page served by the standard library (no extra
packages, works inside a Docker container):

    panel = ControlPanel(port=8765); panel.start(); sim.control = panel
    # open http://localhost:8765

Threading: the HTTP thread only appends commands to a queue and reads a
snapshot; SwarmSim.step() calls `apply(sim)`, which is the only code that
touches simulator state. Every command is applied at the start of the next
step and logged in the event log (so it appears in the submitted logs).

The BER slider value is applied as an extra per-hop loss probability
(see comms.Network.ber); 0 = no extra loss, 1 = every link is dead.
"""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = """<!doctype html><meta charset=utf-8><title>UAV-X control panel</title>
<meta name=viewport content="width=device-width,initial-scale=1">
<style>
body{font:15px system-ui,sans-serif;margin:1.2rem;max-width:42rem}
h1{font-size:1.2rem} table{border-collapse:collapse;width:100%}
td,th{border-bottom:1px solid #8884;padding:.35rem .5rem;text-align:left}
button{padding:.3rem .7rem;margin-right:.3rem;cursor:pointer}
input[type=range]{width:100%} .bad{color:#c0392b;font-weight:600}
</style>
<h1>UAV-X control panel</h1>
<p>Sim time: <b id=t>-</b> s &nbsp; GCS-connected UAVs: <b id=conn>-</b></p>
<h2 style="font-size:1rem">Communication bit-error level: <span id=bv>0.00</span></h2>
<input id=ber type=range min=0 max=1 step=0.01 value=0>
<h2 style="font-size:1rem">Disturbances</h2>
<p>Duration <input id=dur type=number value=60 min=5 max=900 style="width:5rem"> s &nbsp;
<button onclick="ev('blackout')">Swarm radio blackout</button>
<button onclick="ev('gcs_blackout')">GCS radio blackout</button><br><br>
<button onclick="ev('priority')">New high-priority region</button>
<button onclick="ev('restore')">Restore all radios</button></p>
<h2 style="font-size:1rem">UAVs</h2>
<table><thead><tr><th>UAV<th>Status<th>Battery<th>Radio<th>Switch off</tr></thead>
<tbody id=rows></tbody></table>
<script>
const $=id=>document.getElementById(id);
async function post(p,b){await fetch(p,{method:'POST',body:JSON.stringify(b)})}
$('ber').oninput=e=>{$('bv').textContent=(+e.target.value).toFixed(2);
  post('/ber',{value:+e.target.value})};
async function off(id,mode){await post('/off',{uav:id,mode:mode})}
async function ev(k){await post('/event',{kind:k,duration:+$('dur').value})}
async function tick(){
  try{const s=await (await fetch('/state')).json();
    $('t').textContent=s.t.toFixed(0); $('conn').textContent=s.connected+' / '+s.uavs.length;
    if(document.activeElement!==$('ber')){$('ber').value=s.ber;$('bv').textContent=s.ber.toFixed(2)}
    $('rows').innerHTML=s.uavs.map(u=>`<tr><td>UAV${u.id}<td class="${u.status=='ACTIVE'?'':'bad'}">${u.status}
      <td>${u.battery.toFixed(0)} %<td>${u.radio?'up':'<span class=bad>down</span>'}
      <td><button onclick="off(${u.id},'full')">Power off</button>
      <button onclick="off(${u.id},'radio')">Radio off</button></tr>`).join('');
  }catch(e){}
  setTimeout(tick,500)}
tick();
</script>"""


class ControlPanel:
    def __init__(self, port=8765, host="127.0.0.1"):
        self.port = port
        self.host = host
        self._lock = threading.Lock()
        self._queue = []                  # pending commands, applied by apply()
        self._state = {"t": 0.0, "ber": 0.0, "connected": 0, "uavs": []}
        self._server = None

    # ---- called from the HTTP thread -------------------------------------
    def submit(self, cmd):
        with self._lock:
            self._queue.append(cmd)

    def state(self):
        with self._lock:
            return dict(self._state)

    # ---- called from the simulation thread --------------------------------
    def apply(self, sim):
        with self._lock:
            cmds, self._queue = self._queue, []
        for c in cmds:
            if c.get("cmd") == "ber":
                sim.set_ber(c["value"])
            elif c.get("cmd") == "off":
                uid = int(c["uav"])
                if 1 <= uid <= len(sim.uavs):
                    done = sim.power_off(uid, c.get("mode", "full"))
                    sim.log(f"CONTROL: UAV{uid} switched off ({c.get('mode', 'full')})"
                            + ("" if done else " - ignored, UAV not active"))
            elif c.get("cmd") == "event":
                k, dur = c["kind"], float(c.get("duration", 60.0))
                sim.log(f"CONTROL: {k}" + (f" for {dur:.0f}s" if k.endswith("blackout") else ""))
                if k == "blackout":
                    sim.inject_blackout(dur)
                elif k == "gcs_blackout":
                    sim.inject_gcs_blackout(dur)
                elif k == "priority":
                    sim.inject_new_poi(None)
                elif k == "restore":
                    sim.clear_faults()
                    sim.gcs_down_until = -1.0
        snap = {
            "t": sim.t, "ber": sim.net.ber,
            "connected": sum(1 for u in sim.uavs if sim.net.connected(u.id)),
            "uavs": [{"id": u.id, "status": str(u.status), "battery": float(u.battery),
                      "radio": bool(u.radio_ok)} for u in sim.uavs],
        }
        with self._lock:
            self._state = snap

    # ---- server -----------------------------------------------------------
    def start(self):
        panel = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, body, ctype="application/json"):
                data = body.encode() if isinstance(body, str) else body
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                if self.path == "/state":
                    self._send(json.dumps(panel.state()))
                else:
                    self._send(PAGE, "text/html; charset=utf-8")

            def do_POST(self):
                try:
                    n = int(self.headers.get("Content-Length", 0))
                    body = json.loads(self.rfile.read(n) or b"{}")
                    if self.path == "/ber":
                        panel.submit({"cmd": "ber", "value": float(body["value"])})
                    elif self.path == "/event":
                        kind = str(body["kind"])
                        if kind not in ("blackout", "gcs_blackout", "priority", "restore"):
                            raise ValueError(kind)
                        panel.submit({"cmd": "event", "kind": kind,
                                      "duration": min(900.0, max(1.0, float(body.get("duration", 60))))})
                    elif self.path == "/off":
                        panel.submit({"cmd": "off", "uav": int(body["uav"]),
                                      "mode": "radio" if body.get("mode") == "radio" else "full"})
                    self._send("{}")
                except (ValueError, KeyError, TypeError):
                    self.send_response(400)
                    self.end_headers()

        self._server = ThreadingHTTPServer((self.host, self.port), H)
        threading.Thread(target=self._server.serve_forever, daemon=True).start()
        return self

    def stop(self):
        if self._server:
            self._server.shutdown()
