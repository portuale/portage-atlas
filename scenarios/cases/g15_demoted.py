import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E="8"
def E_(**kw): return dict(EAPI=E, **kw)
def go(t, eb, atoms=["app/p"], opts={}, **kw):
    print("########", t)
    case(runs=[(atoms, opts)], ebuilds=eb, **kw)
a = {"app/a-1": E_(), "app/a-2": E_(), "app/q-1": E_(RDEPEND="app/a")}
go("missing_vs_demoted", {**a, "app/p-1": E_(RDEPEND="app/q || ( app/missing <app/a-2 )")})
go("control_no_missing", {**a, "app/p-1": E_(RDEPEND="app/q || ( <app/a-2 )")})
go("control_demoted_first", {**a, "app/p-1": E_(RDEPEND="app/q || ( <app/a-2 app/missing )")})
