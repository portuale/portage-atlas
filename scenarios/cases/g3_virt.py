import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E=lambda **k: {"EAPI":"8", **k}
def go(t, ebuilds, atoms=["app-misc/p"], opts={}, **kw):
    print("#########", t); case(runs=[(atoms, opts)], ebuilds=ebuilds, **kw)
P={"app-misc/p-1":E(RDEPEND="virtual/v")}
V1={"virtual/v-1":E(RDEPEND="dev-libs/old"), "dev-libs/old-1":E()}
go("missing dep in new virtual", {**P, **V1, "virtual/v-2":E(RDEPEND="dev-libs/nothere")})
go("masked dep", {**P, **V1, "virtual/v-2":E(RDEPEND="dev-libs/new"), "dev-libs/new-1":E(KEYWORDS="~x86")})
go("nested", {**P, **V1, "virtual/v-2":E(RDEPEND="virtual/w"), "virtual/w-1":E(RDEPEND="dev-libs/nothere")})
go("usedep unmet ignored", {**P, **V1, "virtual/v-2":E(RDEPEND="dev-libs/new[foo]"), "dev-libs/new-1":E(IUSE="foo")})
go("blocker", {**P, **V1, "virtual/v-2":E(RDEPEND="!dev-libs/nothere dev-libs/new"), "dev-libs/new-1":E()})
go("slots bug382557", {**P, "virtual/v-1":E(SLOT="1",RDEPEND="dev-libs/old"), "virtual/v-2":E(SLOT="2",RDEPEND="dev-libs/nothere"), "dev-libs/old-1":E()})
go("virt update", {**P, **V1, "virtual/v-2":E(RDEPEND="dev-libs/nothere")}, atoms=["@world"], opts={"--update":True,"--deep":True}, world=["app-misc/p"], installed={"app-misc/p-1":E(RDEPEND="virtual/v"),"virtual/v-1":E(RDEPEND="dev-libs/old"),"dev-libs/old-1":E()})
go("installed virt missing dep", {**P, **V1}, opts={"--update":True,"--deep":True}, installed={"virtual/v-2":E(RDEPEND="dev-libs/nothere")})
go("installed virt invalid rdepend", {**P, **V1}, opts={"--update":True,"--deep":True}, installed={"virtual/v-1":E(RDEPEND="|| (")})
go("no fallback", {**P, "virtual/v-2":E(RDEPEND="dev-libs/nothere")})
