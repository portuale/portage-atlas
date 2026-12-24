import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E=lambda **k: {"EAPI":"8", **k}
def go(t, ebuilds, atoms=["dev-libs/a"], **kw):
    print("#########", t); case(runs=[(atoms, kw.pop("opts",{}))], ebuilds=ebuilds, **kw)
go("rdep cycle", {"dev-libs/a-1":E(RDEPEND="dev-libs/b"), "dev-libs/b-1":E(RDEPEND="dev-libs/a")})
go("self rdep", {"dev-libs/a-1":E(RDEPEND="dev-libs/a")})
go("idepend cycle", {"dev-libs/a-1":E(IDEPEND="dev-libs/b"), "dev-libs/b-1":E(RDEPEND="dev-libs/a")})
go("pdepend cycle", {"dev-libs/a-1":E(PDEPEND="dev-libs/b"), "dev-libs/b-1":E(RDEPEND="dev-libs/a")})
go("pdepend both", {"dev-libs/a-1":E(PDEPEND="dev-libs/b"), "dev-libs/b-1":E(PDEPEND="dev-libs/a")})
go("dep+rdep", {"dev-libs/a-1":E(DEPEND="dev-libs/b"), "dev-libs/b-1":E(RDEPEND="dev-libs/a")})
go("3 cycle two args", {"dev-libs/a-1":E(RDEPEND="dev-libs/b"), "dev-libs/b-1":E(RDEPEND="dev-libs/c"), "dev-libs/c-1":E(RDEPEND="dev-libs/a dev-libs/d"), "dev-libs/d-1":E(RDEPEND="dev-libs/c")})
go("cycle one installed", {"dev-libs/a-1":E(RDEPEND="dev-libs/b"), "dev-libs/b-1":E(RDEPEND="dev-libs/a"), "dev-libs/b-2":E(RDEPEND="dev-libs/a")}, installed={"dev-libs/b-1":E(RDEPEND="dev-libs/a"),"dev-libs/a-1":E(RDEPEND="dev-libs/b")}, opts={"--update":True,"--deep":True})
