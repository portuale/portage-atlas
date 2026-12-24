import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E="8"
def E_(**kw): return dict(EAPI=E, **kw)
def go(t, eb, atoms=["app/p"], opts={}, **kw):
    if len(sys.argv)>1 and t.split()[0] not in sys.argv[1:]: return
    print("########", t)
    case(runs=[(atoms, opts)], ebuilds=eb, **kw)
def p(dep): return {"app/p-1": E_(RDEPEND=dep)}
x = {f"app/{n}-1": E_() for n in "abcd"}
go("nestedfail", {**x, **p("|| ( ( || ( app/missing app/a ) app/b ) app/missing2 )")})
go("nested_ctl", {**x, **p("|| ( ( || ( app/d app/a ) app/b ) app/c )")})
# nested: unavailable inner branch, second outer arm installed
# virtual with || inside
v = {"virtual/v-1": E_(RDEPEND="|| ( app/c app/b )")}
go("virt_or_inst", {**x, **v, **p("|| ( virtual/v app/a )")}, installed={"app/a-1": E_()})
v = {"virtual/v-1": E_(RDEPEND="app/b")}
go("virtinst_ctl", {**x, **v, **p("|| ( virtual/v app/a )")}, installed={"app/a-1": E_(), "app/b-1": E_(), "virtual/v-1": E_(RDEPEND="app/b")})
go("virt_second", {**x, **v, **p("|| ( app/c virtual/v )")}, installed={"app/b-1": E_()})
go("virt_second_ctl", {**x, **p("|| ( app/c app/b )")}, installed={"app/b-1": E_()})
v = {"virtual/v-1": E_(RDEPEND="app/b")}
go("virt_world", {**x, **v, **p("|| ( virtual/v app/a )")}, installed={"app/a-1": E_()}, atoms=["@world"], opts={"--update":True,"--deep":True}, world=["app/p"])
# installed-slot promotion
s = {"app/a-1": E_(SLOT="1"), "app/a-2": E_(SLOT="2"), "app/b-1": E_()}
go("slotpromo", {**s, **p("|| ( app/a:2 app/b )")}, installed={"app/a-1": E_(SLOT="1"), "app/b-1": E_()})
go("anyslot", {**s, **p("|| ( app/b app/a:2 )")}, installed={"app/a-1": E_(SLOT="1")})
# use deps
u = {"app/a-1": E_(IUSE="x"), "app/b-1": E_(IUSE="x")}
go("usemask_downmiss", {**u, **p("|| ( app/missing app/a[x] )")}, profile={"use.mask": ("x",)})
go("usemask_ctl", {**u, **p("app/a[x]")}, profile={"use.mask": ("x",)})
go("usedep_inst", {**u, **p("|| ( app/a[x] app/b )")}, installed={"app/a-1": E_(IUSE="x")})
go("usedep_two", {**u, **p("|| ( app/a[x] app/b[x] )")}, installed={"app/b-1": E_(IUSE="x")})
go("useforce", {**u, **p("|| ( app/a[-x] app/b )")}, user_config={}, profile={"use.force": ("x",)})
# all_in_graph promotion
go("ingraph", {**x, **p("app/q || ( app/a app/b )"), "app/q-1": E_(RDEPEND="app/b")})
go("ingraph2", {**x, **p("|| ( app/a app/b ) app/q"), "app/q-1": E_(RDEPEND="app/r"), "app/r-1": E_(RDEPEND="app/b")})
# onlydeps circular
g = {**p("|| ( app/q app/a )"), "app/a-1": E_(), "app/q-1": E_(DEPEND="app/p")}
go("onlydeps", g, atoms=["app/p"], opts={"--onlydeps": True})
go("onlydeps_self", {"app/p-1": E_(), "app/p-2": E_(DEPEND="|| ( <app/p-2 app/a )"), **x}, opts={"--onlydeps": True})
# other-bins when nothing available
go("masked_inst", {**x, **p("|| ( app/a app/b )")}, installed={"app/b-1": E_()}, user_config={"package.mask": ("app/a", "app/b")})
