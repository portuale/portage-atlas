import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E = lambda **k: {"EAPI": "8", **k}
case(runs=[(["dev-libs/a","dev-libs/b"], {"--nodeps": True})], ebuilds={"dev-libs/a-1": E(RDEPEND="dev-libs/b"), "dev-libs/b-1": E()})
eb={"sys-apps/portage-2": E(RDEPEND="dev-libs/a"), "dev-libs/a-1": E(RDEPEND="sys-apps/portage")}
case(runs=[(["sys-apps/portage"], {}), (["dev-libs/a"], {})], ebuilds=eb, installed={"sys-apps/portage-1": E()})
