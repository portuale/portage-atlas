import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
e = lambda **k: dict({"EAPI": "8"}, **k)
# y is needed only by x-2, which loses; y's pin on z-1 must not count
for bt in ({}, {"--backtrack": 0}):
    case(ebuilds={"dev-libs/a-1": e(RDEPEND="dev-libs/x dev-libs/z dev-libs/b"),
                   "dev-libs/b-1": e(RDEPEND="<dev-libs/x-2"),
                   "dev-libs/x-1": e(), "dev-libs/x-2": e(RDEPEND="dev-libs/y"),
                   "dev-libs/y-1": e(RDEPEND="<dev-libs/z-2"),
                   "dev-libs/z-1": e(), "dev-libs/z-2": e()},
          runs=[(["dev-libs/a"], bt)])
