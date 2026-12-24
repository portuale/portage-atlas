import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# --deep=N: a virtual's children count at the virtual's own depth in Portage
def e(v, rd=""): return {"EAPI": "8", "RDEPEND": rd}
for cat in ("virtual", "dev-libs"):
    print("##### middle category", cat)
    eb = {"app-misc/p-1": e(1, cat + "/v"), cat + "/v-1": e(1, "dev-libs/q"),
          "dev-libs/q-1": e(1, "dev-libs/l"), "dev-libs/q-2": e(1, "dev-libs/l"),
          "dev-libs/l-1": e(1), "dev-libs/l-2": e(1)}
    inst = {k: eb[k] for k in ("app-misc/p-1", cat + "/v-1", "dev-libs/q-1", "dev-libs/l-1")}
    case(runs=[(["@world"], {"--update": True, "--deep": d}) for d in (1, 2, 3)],
         ebuilds=eb, installed=inst, world=["app-misc/p"])
