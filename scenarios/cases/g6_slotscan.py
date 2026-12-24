import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E = lambda **k: {"EAPI": "8", **k}
# installed blocker declared by x:1, while x:2 is walked
case(runs=[(["dev-libs/b", "dev-libs/x:2"], {}), (["dev-libs/b"], {})],
     ebuilds={"dev-libs/b-1": E(), "dev-libs/x-1": E(SLOT="1", RDEPEND="!dev-libs/b"), "dev-libs/x-2": E(SLOT="2")},
     installed={"dev-libs/x-1": E(SLOT="1", RDEPEND="!dev-libs/b"), "dev-libs/x-2": E(SLOT="2")},
     world=["dev-libs/x:1", "dev-libs/x:2"])
