import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
def p(**k): return dict({"EAPI": "8"}, **k)
for label, o in (("--changed-slot", {"--usepkg": True, "--changed-slot": True}), ("control", {"--usepkg": True})):
    print("#####", label)
    case(runs=[(["dev-libs/a"], o)], ebuilds={"dev-libs/a-1": p(SLOT="2")}, binpkgs={"dev-libs/a-1": p(SLOT="1")})
print("##### installed old slot, binary old slot, -u --changed-slot")
case(runs=[(["dev-libs/a"], {"--usepkg": True, "--changed-slot": True, "--update": True})],
     ebuilds={"dev-libs/a-1": p(SLOT="2")}, installed={"dev-libs/a-1": p(SLOT="1")}, binpkgs={"dev-libs/a-1": p(SLOT="1")})
