import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
e = lambda **k: dict({"EAPI": "8"}, **k)
case(ebuilds={"dev-libs/a-1": e(PDEPEND="dev-libs/b"), "dev-libs/b-1": e()},
      runs=[(["dev-libs/a"], {"--buildpkgonly": True}),
            (["dev-libs/a", "dev-libs/b"], {"--buildpkgonly": True})])
# dependency already satisfied by the installed version, upgrade merged too
case(ebuilds={"dev-libs/a-2": e(DEPEND="dev-libs/b", RDEPEND="dev-libs/b"), "dev-libs/b-2": e()},
      installed={"dev-libs/a-1": e(), "dev-libs/b-1": e()},
      runs=[(["dev-libs/a", "dev-libs/b"], {"--buildpkgonly": True}),
            (["dev-libs/a"], {"--buildpkgonly": True, "--update": True, "--deep": True})])
# control: same shape, child not installed (the dependency is really unmet)
case(ebuilds={"dev-libs/a-2": e(DEPEND="dev-libs/b", RDEPEND="dev-libs/b"), "dev-libs/b-2": e()},
      installed={"dev-libs/a-1": e()},
      runs=[(["dev-libs/a", "dev-libs/b"], {"--buildpkgonly": True})])
