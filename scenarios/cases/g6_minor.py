import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E = lambda **k: {"EAPI": "8", **k}
eb={"dev-libs/a-1": E(RDEPEND="|| ( dev-libs/b ) || ( dev-libs/b:1 )"), "dev-libs/b-1": E(SLOT="1"), "dev-libs/b-2": E(SLOT="2")}
case(runs=[(["dev-libs/a"], {})], ebuilds=eb)
# control: plain atoms
eb={"dev-libs/a-1": E(RDEPEND="dev-libs/b dev-libs/b:1"), "dev-libs/b-1": E(SLOT="1"), "dev-libs/b-2": E(SLOT="2")}
case(runs=[(["dev-libs/a"], {})], ebuilds=eb)
# same slot
eb={"dev-libs/a-1": E(RDEPEND="|| ( dev-libs/b ) || ( <dev-libs/b-2 )"), "dev-libs/b-1": E(), "dev-libs/b-2": E()}
case(runs=[(["dev-libs/a"], {}), (["dev-libs/a"], {"--backtrack": 0})], ebuilds=eb)
# virtual category
eb={"dev-libs/a-1": E(RDEPEND="virtual/b <virtual/b-2"), "virtual/b-1": E(), "virtual/b-2": E()}
case(runs=[(["dev-libs/a"], {}), (["dev-libs/a"], {"--backtrack": 0})], ebuilds=eb)
