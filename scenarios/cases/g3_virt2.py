import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E=lambda **k: {"EAPI":"8", **k}
def go(t, ebuilds, atoms=["app-misc/p"], opts={}, **kw):
    print("#########", t); case(runs=[(atoms, opts)], ebuilds=ebuilds, **kw)
P={"app-misc/p-1":E(RDEPEND="virtual/v")}
V={**P, "virtual/v-1":E(RDEPEND="dev-libs/old"), "dev-libs/old-1":E(), "virtual/v-2":E(RDEPEND="dev-libs/nothere")}
go("backtrack=0", V, opts={"--backtrack":0})
go("control default backtrack", V)
go("backtrack=0 slots", {**P, "virtual/v-1":E(SLOT="1",RDEPEND="dev-libs/old"), "virtual/v-2":E(SLOT="2",RDEPEND="dev-libs/nothere"), "dev-libs/old-1":E()}, opts={"--backtrack":0})
go("installed masked dep", {**P, "virtual/v-1":E(RDEPEND="dev-libs/old"), "dev-libs/old-1":E(), "virtual/v-2":E(RDEPEND="dev-libs/new"), "dev-libs/new-1":E(KEYWORDS="~x86")}, installed={"dev-libs/new-1":E(KEYWORDS="~x86")})
go("nodeps", V, atoms=["virtual/v"], opts={"--nodeps":True})
go("or in virtual", {**P, "virtual/v-1":E(RDEPEND="dev-libs/old"), "dev-libs/old-1":E(), "virtual/v-2":E(RDEPEND="|| ( dev-libs/nothere dev-libs/new )"), "dev-libs/new-1":E()})
go("direct atom =virtual-2 backtrack0", V, atoms=["virtual/v"], opts={"--backtrack":0})
