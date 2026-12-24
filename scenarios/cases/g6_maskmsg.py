import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E = lambda **k: {"EAPI": "8", **k}
eb={"dev-libs/a-1": E(RDEPEND="dev-libs/c"), "dev-libs/c-1": E(RDEPEND="!!dev-libs/b"), "dev-libs/b-1": E()}
case(runs=[(["dev-libs/a"], {}), (["dev-libs/a"], {"--backtrack": 0}), (["dev-libs/c"], {})], ebuilds=eb, installed={"dev-libs/b-1": E()}, world=["dev-libs/b"])
# control: same without the world entry
case(runs=[(["dev-libs/a"], {})], ebuilds=eb, installed={"dev-libs/b-1": E()})
# control: soft blocker
eb["dev-libs/c-1"] = E(RDEPEND="!dev-libs/b")
case(runs=[(["dev-libs/a"], {})], ebuilds=eb, installed={"dev-libs/b-1": E()}, world=["dev-libs/b"])
