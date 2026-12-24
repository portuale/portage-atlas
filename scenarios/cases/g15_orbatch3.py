import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E="8"
def E_(**kw): return dict(EAPI=E, **kw)
def go(t, eb, atoms=["app/p"], opts={}, **kw):
    if len(sys.argv)>1 and t.split()[0] not in sys.argv[1:]: return
    print("########", t)
    case(runs=[(atoms, opts)], ebuilds=eb, **kw)
def p(dep): return {"app/p-1": E_(RDEPEND=dep)}
x = {f"app/{n}-1": E_() for n in "abcd"}
g = {"app/a-1": E_(), "app/a-2": E_(), **p("app/a || ( app/missing <app/a-2 )")}
go("downsolve", g, installed={"app/a-2": E_()})
go("downsolve_ctl", {**g, **p("app/a || ( <app/a-2 )")}, installed={"app/a-2": E_()})
go("nested_common", {**x, **p("|| ( ( app/a || ( app/b app/c ) ) app/d )")})
go("nested_common_ctl", {**x, **p("|| ( ( app/a app/b ) app/d )")})
go("nested_inst", {**x, **p("|| ( app/d ( app/a || ( app/b app/c ) ) )")}, installed={"app/a-1": E_(), "app/b-1": E_()})
go("nested_inst_ctl", {**x, **p("|| ( app/d ( app/a app/b ) )")}, installed={"app/a-1": E_(), "app/b-1": E_()})
go("nested_uc", {**x, **p("|| ( app/d ( || ( app/b app/c ) ) )")}, installed={"app/b-1": E_()})
go("nested_direct", {**x, **p("|| ( app/d || ( app/b app/c ) )")}, installed={"app/b-1": E_()})
go("onlydeps_nomiss", {"app/p-1": E_(), "app/p-2": E_(DEPEND="|| ( <app/p-2 app/missing )")}, opts={"--onlydeps": True})
go("onlydeps_q", {**p("|| ( app/q app/a )"), "app/a-1": E_(), "app/q-1": E_(DEPEND="app/p")}, opts={"--onlydeps": True})
# depclean: virtual arm / nested arm
v = {"virtual/v-1": E_(RDEPEND="app/b")}
go("depclean_virt", {**x, **v, **p("|| ( virtual/v app/a )")}, installed={"app/a-1": E_(), "virtual/v-1": E_(RDEPEND="app/b"), "app/p-1": E_(RDEPEND="|| ( virtual/v app/a )")}, world=["app/p"], atoms=[], opts={"--depclean": True})
go("depclean_nested", {**x}, installed={"app/a-1": E_(), "app/b-1": E_(), "app/d-1": E_(), "app/p-1": E_(RDEPEND="|| ( ( app/a || ( app/b app/c ) ) app/d )")}, world=["app/p"], atoms=[], opts={"--depclean": True})
go("deep_nested", {**x, **p("|| ( ( app/a || ( app/b app/c ) ) app/d )")}, installed={"app/a-1": E_(), "app/b-1": E_(), "app/p-1": E_(RDEPEND="|| ( ( app/a || ( app/b app/c ) ) app/d )")}, world=["app/p"], atoms=["@world"], opts={"--update": True, "--deep": True})
