import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
P = {"EAPI": "8", "SLOT": "1", "DEPEND": "dev-libs/l:0/2=", "RDEPEND": "dev-libs/l:0/2="}
for slot in ("1", "2"):
    print("###### no ebuild for p, only a binary in SLOT", slot)
    case(ebuilds={"dev-libs/l-2": {"EAPI": "8", "SLOT": "0/2"}},
         binpkgs={"app-misc/p-1": {**P, "SLOT": slot, "BUILD_TIME": "2"}, "dev-libs/l-2": {"EAPI": "8", "SLOT": "0/2"}},
         installed={"app-misc/p-1": {**P, "DEPEND": "dev-libs/l:0/1=", "RDEPEND": "dev-libs/l:0/1=", "BUILD_TIME": "1"}, "dev-libs/l-2": {"EAPI": "8", "SLOT": "0/2"}},
         world=["app-misc/p"], runs=[(["@world"], {"--update": True, "--deep": True, "--usepkg": True})])
