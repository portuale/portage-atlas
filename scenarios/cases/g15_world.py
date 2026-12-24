import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E="8"
def E_(**kw): return dict(EAPI=E, **kw)
x = {f"app/{n}-1": E_() for n in "abcd"}
for t, dep in [("nested", "|| ( ( app/a || ( app/b app/c ) ) app/d )"), ("control_flat", "|| ( ( app/a app/b ) app/d )")]:
    print("########", t)
    case(runs=[(["@world"], {"--update": True, "--deep": True})], ebuilds={**x, "app/p-1": E_(RDEPEND=dep)},
         installed={"app/a-1": E_(), "app/b-1": E_(), "app/p-1": E_(RDEPEND=dep)}, world=["app/p"])
