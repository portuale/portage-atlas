import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E="8"
def E_(**kw): return dict(EAPI=E, **kw)
def go(t, eb, atoms=["app/p"], opts={}, **kw):
    print("########", t)
    case(runs=[(atoms, opts)], ebuilds=eb, **kw)
a = {"app/a-1": E_(), "app/b-1": E_(IUSE="x")}
v = {"virtual/v-1": E_(RDEPEND="app/b[x]")}
P = {"app/p-1": E_(RDEPEND="|| ( virtual/v app/a )")}
go("usemasked_dep", {**a, **v, **P}, profile={"use.mask": ("x",)})
v = {"virtual/v-1": E_(RDEPEND="app/b")}
go("masked_dep_bt0", {**a, **v, **P}, user_config={"package.mask": ("app/b",)}, opts={"--backtrack": 0})
go("provider_installed_ctl", {**a, **v, **P}, installed={"app/a-1": E_(), "app/b-1": E_(IUSE="x")})
