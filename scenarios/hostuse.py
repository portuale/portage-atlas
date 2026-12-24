"""Ask Portage and Portuale which USE flags each package would get with this machine's configuration.

    python3 -B scenarios/hostuse.py PATH-TO-emerge [PACKAGES]

One visible ebuild per package name, in batches of `--pretend --nodeps` runs of both programs; nothing
is built or written outside work/hostuse. PACKAGES limits the number (default: all). The report says
which packages have different USE, USE_EXPAND or repository text on their merge-list line.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "atlas", "build.py")) as f:
    COMMIT = re.search(r'^COMMIT = "([0-9a-f]+)"', f.read(), re.M)[1]
SOURCE = os.path.join(ROOT, ".cache", "src-" + COMMIT[:12])
OUT = os.path.join(ROOT, "work", "hostuse")
FLAGS = ["--pretend", "--verbose", "--nodeps", "--color=n", "--ignore-default-opts"]

LIST = """
import portage, sys
db = portage.db[portage.root]["porttree"].dbapi
from portage.dep import check_required_use
settings = portage.config(clone=portage.settings)
for cp in db.cp_all():
    best = db.xmatch("bestmatch-visible", cp)
    if not best:
        continue
    # A package whose REQUIRED_USE fails stops a whole Portage run.
    required, eapi = db.aux_get(best, ["REQUIRED_USE", "EAPI"])
    settings.setcpv(best, mydb=db)
    try:
        if required and not check_required_use(required, settings["PORTAGE_USE"].split(), lambda f: True, eapi=eapi):
            continue
    except portage.exception.InvalidDependString:
        continue
    print(best)
"""


def lines(out):
    """cpv -> the variables of its merge-list line."""
    found = {}
    for m in re.finditer(r"^\[ebuild[^\]]*\]\s+(\S+?)(?::\S*)?(?:::\S+)?\s(.*)$", out, re.M):
        found[m[1]] = dict(re.findall(r'(\w+)="([^"]*)"', m[2]))
    return found


def clean(value):
    """Flags without the change marks, which depend on the installed package."""
    return sorted(t.strip("()").rstrip("*%") + ("!" if t.startswith("(") else "") for t in value.split())


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    emerge = os.path.abspath(sys.argv[1])
    os.makedirs(OUT, exist_ok=True)
    env = dict(os.environ, NOCOLOR="1", PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=os.path.join(SOURCE, "lib"))
    listed = subprocess.run([sys.executable, "-B", "-W", "ignore", "-c", LIST], capture_output=True, errors="replace",
                            text=True, env=env, check=True).stdout.split()
    if len(sys.argv) > 2:
        step = max(1, len(listed) // int(sys.argv[2]))
        listed = listed[::step]
    print(len(listed), "packages")
    portage = [sys.executable, "-B", "-W", "ignore", os.path.join(SOURCE, "bin", "emerge")]
    results = {"portage": {}, "portuale": {}}
    for start in range(0, len(listed), 500):
        atoms = ["=" + x for x in listed[start:start + 500]]
        for name, command, environment in (("portage", portage, env), ("portuale", [emerge], dict(os.environ, NOCOLOR="1"))):
            p = subprocess.run([*command, *FLAGS, *atoms], capture_output=True, errors="replace", env=environment, cwd=OUT)
            found = lines(p.stdout)
            results[name].update(found)
            if not found:
                print(f"!!! {name}: status {p.returncode}, no list for batch {start}")
                print((p.stdout + p.stderr)[-1500:])
                return 1
    theirs, ours = results["portage"], results["portuale"]
    both = sorted(set(theirs) & set(ours))
    diff = []
    for cpv in both:
        a, b = theirs[cpv], ours[cpv]
        keys = [k for k in sorted(set(a) | set(b)) if clean(a.get(k, "")) != clean(b.get(k, ""))]
        if keys:
            diff.append((cpv, keys, a, b))
    print(f"compared {len(both)}; only Portage {len(set(theirs) - set(ours))}; "
          f"only Portuale {len(set(ours) - set(theirs))}; different {len(diff)}")
    with open(os.path.join(OUT, "diff.txt"), "w") as f:
        for cpv, keys, a, b in diff:
            f.write(f"{cpv}\n")
            f.writelines(f"  {k}\n    portage : {a.get(k, '')}\n    portuale: {b.get(k, '')}\n" for k in keys)
        f.writelines(f"only portage: {c}\n" for c in sorted(set(theirs) - set(ours)))
        f.writelines(f"only portuale: {c}\n" for c in sorted(set(ours) - set(theirs)))
    print("details in", os.path.join(OUT, "diff.txt"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
