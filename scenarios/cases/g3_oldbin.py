import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E=lambda **k: {"EAPI":"8", **k}
def go(t, runs=[(["dev-libs/a"], {"--usepkg":True})], **kw):
    print("#########", t); case(runs=runs, **kw)
go("control: binary a-1 only, no cycle", ebuilds={"dev-libs/b-1":E()}, binpkgs={"dev-libs/a-1":E()})
go("control: ebuild a-2 no cycle + binary a-1", ebuilds={"dev-libs/a-2":E()}, binpkgs={"dev-libs/a-1":E()})
go("cycle, a-1 ebuild and binary", ebuilds={"dev-libs/a-1":E(),"dev-libs/a-2":E(DEPEND="dev-libs/b"), "dev-libs/b-1":E(DEPEND="dev-libs/a")}, binpkgs={"dev-libs/a-1":E()})
go("cycle, a-1 binary only, ebuild a-1 absent", ebuilds={"dev-libs/a-2":E(DEPEND="dev-libs/b"), "dev-libs/b-1":E(DEPEND="dev-libs/a")}, binpkgs={"dev-libs/a-1":E()},runs=[(["dev-libs/a"], {"--usepkg":True}),(["dev-libs/b"], {"--usepkg":True}),(["dev-libs/a"], {"--usepkgonly":True})])
