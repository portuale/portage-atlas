import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E = lambda **k: {"EAPI": "8", **k}
eb={"dev-libs/a-1": E(RDEPEND="dev-libs/c"), "dev-libs/c-1": E(RDEPEND="!!dev-libs/b"), "dev-libs/b-1": E(), "dev-libs/d-1": E(RDEPEND="dev-libs/b")}
case(runs=[(["dev-libs/a","dev-libs/d"], {}), (["dev-libs/a","dev-libs/d"], {"--quiet": True})], ebuilds=eb)
# blocked installed world package
case(runs=[(["dev-libs/a"], {})], ebuilds=eb, installed={"dev-libs/b-1": E()}, world=["dev-libs/b"])
