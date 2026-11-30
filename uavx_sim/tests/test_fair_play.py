"""Fair play (manual section 8): the judged entry point, gazebo/swarm_client.py, and every module it
imports from this repository must never read the simulator's truth (ground_truth.json, the world SDF)
or import the development tools that do (gazebo/cam_test.py)."""

import ast
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEARCH = [os.path.join(ROOT, "gazebo"), ROOT, os.path.join(ROOT, "controllers", "swarm_supervisor")]
DEV_TOOLS = {"cam_test", "fault_drill", "fly_test", "small_test", "plate_zoom", "detector_variants"}


def _resolve(name):
    parts = name.split(".")
    for base in SEARCH:
        for cand in (os.path.join(base, *parts) + ".py", os.path.join(base, *parts, "__init__.py")):
            if os.path.exists(cand):
                return cand
    return None


def _imports(path):
    tree = ast.parse(open(path).read())
    pkg = os.path.dirname(path)
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            out += [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            if n.level:                                   # relative import inside a package
                for a in n.names:
                    base = os.path.join(pkg, *n.module.split(".")) if n.module else pkg
                    out.append(os.path.join(base, a.name + ".py"))
                if n.module:
                    out.append(os.path.join(pkg, *n.module.split(".")) + ".py")
            elif n.module:
                out.append(n.module)
                out += [f"{n.module}.{a.name}" for a in n.names]
    return out


def closure(entry):
    seen, todo = set(), [entry]
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        for name in _imports(p):
            q = name if name.endswith(".py") and os.path.exists(name) else (None if name.endswith(".py") else _resolve(name))
            if q and q not in seen:
                todo.append(q)
    return seen


class FairPlay(unittest.TestCase):
    def test_mission_client_never_reads_truth(self):
        files = closure(os.path.join(ROOT, "gazebo", "swarm_client.py"))
        names = {os.path.splitext(os.path.basename(f))[0] for f in files}
        self.assertTrue({"mav", "ros_image", "geo", "sim", "gcs", "agent"} <= names, names)
        self.assertFalse(names & DEV_TOOLS, f"the mission client imports a dev tool: {names & DEV_TOOLS}")
        for f in files:
            src = open(f).read()
            for word in ("ground_truth.json", "uavsim_runs", ".sdf"):
                self.assertNotIn(word, src, f"{os.path.relpath(f, ROOT)} mentions {word}")


if __name__ == "__main__":
    unittest.main()
