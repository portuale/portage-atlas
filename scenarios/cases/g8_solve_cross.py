import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
e = lambda **k: dict({"EAPI": "8"}, **k)
opts = {}
# conflict on x (x-1 wins, b pins it); x-1 itself pins z-1; z-2 is pulled first by the argument package
for bt in ({}, {"--backtrack": 0}):
    case(ebuilds={"dev-libs/a-1": e(RDEPEND="dev-libs/x dev-libs/z dev-libs/b"),
                   "dev-libs/b-1": e(RDEPEND="<dev-libs/x-2"),
                   "dev-libs/x-1": e(RDEPEND="<dev-libs/z-2"), "dev-libs/x-2": e(),
                   "dev-libs/z-1": e(), "dev-libs/z-2": e()},
          runs=[(["dev-libs/a"], bt)])
