import sys, re; sys.path.insert(0, "scenarios/cases"); from g25_lib import *; record()
src = open(merge.SOURCE + "/lib/_emerge/main.py").read()
fn = src[src.index("def insert_optional_args"):src.index("def parse_opts")]
s = merge.Side("portuale", {"dev-libs/a-1": {}}, "", {})
for o in sorted(set(re.findall(r'"(--[a-z0-9-]+)"\s*:', fn))):
    for v in ("y", "n"):
        rc, out = s.run(["emerge", "--pretend", f"{o}={v}", "dev-libs/a"])
        if rc: print(f"{o}={v}", rc, out.strip().splitlines()[-1][:110])
