import sys, re, ast; sys.path.insert(0, "scenarios/cases"); from g25_lib import *; record()
src = open(merge.SOURCE + "/lib/_emerge/main.py").read()
opts = sorted(set(re.findall(r'^\s+"(--[a-z0-9-]+)"(?=[,:\n])', src, re.M)) | set(re.findall(r'longopt="(--[a-z0-9-]+)"', src)))
s = merge.Side("portuale", {"dev-libs/a-1": {}}, "", {})
rej = {}
for o in opts:
    if o in ("--sync", "--metadata", "--regen"):
        continue
    for argv in ([o], [o + "=y"]):
        rc, out = s.run(["emerge", "--pretend", *argv, "dev-libs/a"])
        if rc == 0:
            break
    if rc:
        rej[o] = (rc, out.strip().splitlines()[-1][:170] if out.strip() else "")
print(len(opts))
for k, v in rej.items():
    print(k, v)
