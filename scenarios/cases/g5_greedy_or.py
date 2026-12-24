import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
def s(slot, **k): return dict({"EAPI": "8", "SLOT": slot}, **k)
# the blocker sits in a || branch that is not the chosen one
for label, dep in (("blocker in unchosen || branch", "|| ( dev-libs/x ( dev-libs/y !dev-libs/a:1 ) )"),
                   ("control: no blocker", "|| ( dev-libs/x dev-libs/y )")):
    print("#####", label)
    case(runs=[(["dev-libs/a"], {"--update": True})],
         ebuilds={"dev-libs/a-1": s("1"), "dev-libs/a-1.1": s("1"), "dev-libs/a-2": s("2", RDEPEND=dep),
                  "dev-libs/x-1": s("0"), "dev-libs/y-1": s("0")},
         installed={"dev-libs/a-1": s("1"), "dev-libs/x-1": s("0")})
