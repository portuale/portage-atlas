import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# world package a needs <b-2; upgrade of b under switches that limit complete-mode auto enabling
def go(title, b1, b2, opts, slot=False):
    print("#####", title)
    case(runs=[(["dev-libs/b"], opts)],
         ebuilds={"dev-libs/a-1": {"EAPI": "8", "RDEPEND": "<dev-libs/b-2"},
                  "dev-libs/b-1": b1, "dev-libs/b-2": b2},
         installed={"dev-libs/a-1": {"EAPI": "8", "RDEPEND": "<dev-libs/b-2"}, "dev-libs/b-1": b1},
         world=["dev-libs/a"])
plain = {"EAPI": "8"}
go("control default", plain, plain, {})
go("ver=n, use change", {"EAPI": "8"}, {"EAPI": "8", "IUSE": "x"}, {"--complete-graph-if-new-ver": "n"})
go("ver=n use=n", {"EAPI": "8"}, {"EAPI": "8", "IUSE": "x"}, {"--complete-graph-if-new-ver": "n", "--complete-graph-if-new-use": "n", "--rebuild-if-new-slot": "n"})
go("ver=n, subslot change", {"EAPI": "8", "SLOT": "0/1"}, {"EAPI": "8", "SLOT": "0/2"}, {"--complete-graph-if-new-ver": "n"})
