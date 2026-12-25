import sys, re; sys.path.insert(0, "scenarios/cases"); from g25_lib import *; record()
src = open(merge.SOURCE + "/lib/_emerge/main.py").read()
fn = src[src.index("def insert_optional_args"):src.index("def parse_opts")]
names = sorted(set(re.findall(r'"(--?[A-Za-z0-9][a-z0-9-]*)"\s*:', fn)))
print(names)
s = merge.Side("portuale", {"dev-libs/a-1": {}}, "", {})
p = merge.Side("portage", {"dev-libs/a-1": {}}, "", {})
for o in names:
    for v in ("y", "n"):
        rc, out = s.run(["emerge", "--pretend", o, v, "dev-libs/a"])
        if rc:
            prc, _ = p.run(["emerge", "--pretend", o, v, "dev-libs/a"])
            if prc != rc:
                print(o, v, "portage", prc, "portuale", rc, out.strip().splitlines()[-1][:120])
for f in (["--deep", "-p"], ["-p", "-j", "dev-libs/a"], ["-pvk"], ["-pg", "n"], ["-p", "-av", "n"]):
    for x in (p, s):
        rc, out = x.run(["emerge", *f, "dev-libs/a"])
        print(f, x.who, rc, [l for l in out.splitlines() if l.startswith(("[", "emerge", "!!!"))][:2])
