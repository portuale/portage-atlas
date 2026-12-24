import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E="8"
def E_(**kw): return dict(EAPI=E, **kw)
def go(t, dep, aextra):
    print("########", t)
    case(runs=[(["app/p"], {})], ebuilds={"app/p-1": E_(RDEPEND=dep), "app/a-1": E_(**aextra), "app/b-1": E_(), "app/c-1": E_()})
go("overlap_blocker", "|| ( app/a app/b ) || ( app/b app/c )", {"RDEPEND": "!app/b"})
go("control_reordered", "|| ( app/b app/a ) || ( app/b app/c )", {"RDEPEND": "!app/b"})
go("overlap_plain", "|| ( app/a app/b ) || ( app/c app/b )", {})
