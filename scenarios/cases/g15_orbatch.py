import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E="8"
def E_(**kw): return dict(EAPI=E, **kw)
def go(t, eb, atoms=["app/p"], opts={}, **kw):
    if len(sys.argv)>1 and t.split()[0] not in sys.argv[1:]: return
    print("########", t)
    case(runs=[(atoms, opts)], ebuilds=eb, **kw)
def p(dep): return {"app/p-1": E_(RDEPEND=dep)}
x = {f"app/{n}-1": E_() for n in "abcd"}
# nested || inside an arm, one inner branch missing
go("nested", {**x, **p("|| ( ( || ( app/missing app/a ) app/b ) app/c )")})
go("overlap", {**x, **p("|| ( app/a app/b ) || ( app/b app/c )")})
go("overlap_ctl", {**x, **p("|| ( app/b app/a ) || ( app/b app/c )")})
# virtual arm whose dependency is unavailable
v = {"virtual/v-1": E_(RDEPEND="app/missing")}
go("virtbroken", {**x, **v, **p("|| ( virtual/v app/a )")})
# virtual arm not installed provider vs installed second arm
v = {"virtual/v-1": E_(RDEPEND="app/b")}
go("virtinst", {**x, **v, **p("|| ( virtual/v app/a )")}, installed={"app/a-1": E_()})
# downgrade-demoted arm, other arm does not exist
g = {"app/a-1": E_(), "app/a-2": E_(), **p("app/q || ( app/missing =app/a-1 )"), "app/q-1": E_(RDEPEND=">=app/a-2")}
go("downmiss", g)
g = {"app/a-1": E_(), "app/a-2": E_(), **p("|| ( app/missing =app/a-1 )")}
go("downmiss_inst", g, installed={"app/a-2": E_()})
# blocker inside an arm
go("blockarm", {**x, **p("|| ( ( app/a !app/zz ) app/b )")}, installed={"app/a-1": E_(), "app/b-1": E_()})
go("blockarm2", {**x, **p("|| ( app/b ( app/a !app/zz ) )")}, installed={"app/a-1": E_()})
# upgrade consistency (bug 600346)
g = {"app/a-1": E_(), "app/a-2": E_(), "app/a-3": E_(), **p("|| ( =app/a-1 ( >=app/a-2 <app/a-3 ) )")}
go("upg", g)
# slot upgrade
g = {"app/a-1": E_(SLOT="1"), "app/a-2": E_(SLOT="2"), **p("|| ( app/a:1 app/a:2 )")}
go("slotup", g)
go("slotup_inst1", g, installed={"app/a-1": E_(SLOT="1")})
go("slotup_both", g, installed={"app/a-1": E_(SLOT="1"), "app/a-2": E_(SLOT="2")})
