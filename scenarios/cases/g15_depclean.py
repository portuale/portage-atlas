import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
import both
E="8"
def E_(**kw): return dict(EAPI=E, **kw)
def go(t, eb, inst, world=["app/p"]):
    print("########", t)
    p = both._playground(dict(ebuilds=eb, installed=inst, world=world))
    try:
        r = p.run([], options={"--depclean": True})
        print("--- portage: success", r.success, "cleanlist", r.cleanlist)
        both._portuale(p, ["--depclean", "--pretend", "--color=n"])
    finally:
        p.cleanup()
x = {f"app/{n}-1": E_() for n in "abcd"}
for t, dep in [("nested", "|| ( ( app/a || ( app/b app/c ) ) app/d )"), ("control_flat", "|| ( ( app/a app/b ) app/d )")]:
    go(t, x, {"app/a-1": E_(), "app/b-1": E_(), "app/d-1": E_(), "app/p-1": E_(RDEPEND=dep)})
v = {"virtual/v-1": E_(RDEPEND="app/b")}
P = {"app/p-1": E_(RDEPEND="|| ( virtual/v app/a )")}
go("virt_broken", {**x, **v, **P}, {"app/a-1": E_(), "virtual/v-1": E_(RDEPEND="app/b"), **P})
P = {"app/p-1": E_(RDEPEND="|| ( app/a virtual/v )")}
go("virt_broken_ctl_second", {**x, **v, **P}, {"app/a-1": E_(), "virtual/v-1": E_(RDEPEND="app/b"), **P})
