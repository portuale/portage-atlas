import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
for e in ("8",):
    for key in ("RDEPEND", "DEPEND", "PDEPEND"):
        print("#####", key)
        case(runs=[(["dev-libs/a"], {}), (["dev-libs/a"], {"--update": True, "--deep": True})],
             ebuilds={"dev-libs/a-1": {"EAPI": e}, "dev-libs/a-2": {"EAPI": e, key: "<dev-libs/a-2"}},
             installed={"dev-libs/a-1": {"EAPI": e}}, world=["dev-libs/a"])
