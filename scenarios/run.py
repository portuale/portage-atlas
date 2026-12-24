"""Run the scenarios and say which differences found by the pilot are still there.

    python -B scenarios/run.py [PATH-TO-emerge]

The numbers are the rows of reports/portuale-compare-pilot.md. "present": Portuale still
behaves as reported. "gone": it no longer does (read the run before calling it fixed).
"unclear": the run failed where the check needs a plan.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Read, not imported: atlas.build needs the parsers, which only the venv has.
with open(os.path.join(ROOT, "atlas", "build.py")) as f:
    COMMIT = re.search(r'^COMMIT = "([0-9a-f]+)"', f.read(), re.M)[1]


class Run:
    def __init__(self, raw):
        self.ok, self.out = raw["rc"] == 0, raw["out"]
        rows = re.findall(r"^\[(ebuild|binary)[^\]]*\]\s+([^\s:]+)", self.out, re.M)
        self.plan = [(kind, cpv) for kind, cpv in rows]
        self.cpvs = [cpv for _, cpv in rows]


def has(*cpvs):
    return lambda r: any(c in r.cpvs for c in cpvs)


def lacks(cpv):
    return lambda r: cpv not in r.cpvs


def fails(r):
    return not r.ok


def final_build_too_early(r):
    last = max(i for i, c in enumerate(r.cpvs) if c == "sys-apps/systemd-1")
    return last < r.cpvs.index("net-misc/curl-2")


# number: (case, index of the run in the case, check, the check needs a successful run)
CHECKS = {
    1: ("g1_rb_atom", 0, lacks("dev-libs/b-1"), True),
    2: ("g1_rb_cascade", 1, has("dev-libs/c-1", "dev-libs/d-1"), True),
    3: ("g1_rb_binary", 0, lambda r: ("binary", "dev-libs/b-1") in r.plan, True),
    4: ("g4_rebuild", 2, has("dev-libs/b-1"), True),
    5: ("g4_rebuild", 7, lacks("dev-libs/b-1"), True),
    6: ("g3_oldbin", 3, fails, False),
    7: ("g3_slotop", 1, fails, False),
    8: ("g3_slotop", 2, lambda r: "was not rebuilt" in r.out and ("binary", "app-misc/p-1-2") in r.plan, True),
    9: ("g1_ignored_binary", 0, fails, False),
    10: ("g1_ignored_notice", 0, lambda r: "ignored due to" not in r.out, True),
    11: ("g1_abi_binary", 1, fails, False),
    12: ("g2_slotmove", 0, fails, False),
    13: ("g2_virt", 0, has("dev-java/sun-1.5"), True),
    14: ("g3_virt2", 2, fails, False),
    15: ("g2_adds", 2, fails, False),
    16: ("g4_cycle_child", 1, final_build_too_early, True),
    17: ("g3_ign", 5, lambda r: "circular dependencies" in r.out and "before their runtime" in r.out, False),
    18: ("g4_similar", 0, fails, False),
}


def run_case(name, env, tmp):
    result = os.path.join(tmp, name + ".json")
    log = os.path.join(tmp, name + ".log")
    with open(log, "w") as f:
        rc = subprocess.run([sys.executable, "-B", "-W", "ignore", os.path.join(ROOT, "scenarios/cases", name + ".py")],
                            cwd=ROOT, env=dict(env, CMP_JSON=result), stdout=f, stderr=subprocess.STDOUT).returncode
    if rc:
        print(f"case {name} stopped with status {rc}, see {log}")
    try:
        with open(result) as f:
            return [Run(x) for x in json.load(f)]
    except OSError:
        return []


def main():
    env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, ".cache", "src-" + COMMIT[:12], "lib"))
    if len(sys.argv) > 1:
        env["PORTUALE_EMERGE"] = os.path.abspath(sys.argv[1])
    tmp = tempfile.mkdtemp(prefix="scenarios-")
    runs, count = {}, {"present": 0, "gone": 0, "unclear": 0}
    for number, (case, index, check, needs_ok) in CHECKS.items():
        if case not in runs:
            runs[case] = run_case(case, env, tmp)
        r = runs[case][index] if index < len(runs[case]) else None
        if r is None or (needs_ok and not r.ok):
            state = "unclear"
        else:
            state = "present" if check(r) else "gone"
        count[state] += 1
        print(f"{number:3}  {state:8} {case} run {index}")
    print(count, "logs in", tmp)
    return 0


if __name__ == "__main__":
    sys.exit(main())
