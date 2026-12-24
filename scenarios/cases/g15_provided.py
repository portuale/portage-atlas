import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E="8"
def E_(**kw): return dict(EAPI=E, **kw)
x = {f"app/{n}-1": E_() for n in "abc"}
for t, dep in [("second_provided", "|| ( app/a app/b )"), ("control_plain", "app/b"), ("provided_not_in_tree", "|| ( app/a app/zz )"),
               ("control_provided_first", "|| ( app/b app/a )")]:
    print("########", t)
    case(runs=[(["app/p"], {})], ebuilds={**x, "app/p-1": E_(RDEPEND=dep)}, profile={"package.provided": ("app/b-1", "app/zz-1")})
