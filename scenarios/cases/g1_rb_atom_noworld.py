import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
d = {"EAPI": "8", "DEPEND": "dev-libs/a", "RDEPEND": "dev-libs/a"}
case(runs=[(["dev-libs/a"], {"--rebuild-if-unbuilt": True})],
     ebuilds={"dev-libs/a-1": {"EAPI": "8"}, "dev-libs/a-2": {"EAPI": "8"}, "dev-libs/b-1": d},
     installed={"dev-libs/a-1": {"EAPI": "8"}, "dev-libs/b-1": d})
