import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# A binary parent built against a:0/1 conflicts with a user of >=a-2 (a:0/2).
p = {"EAPI": "8", "DEPEND": "dev-libs/a:=", "RDEPEND": "dev-libs/a:="}
pb = {"EAPI": "8", "DEPEND": "dev-libs/a:0/1=", "RDEPEND": "dev-libs/a:0/1="}
eb = {"dev-libs/a-1": {"EAPI": "8", "SLOT": "0/1"}, "dev-libs/a-2": {"EAPI": "8", "SLOT": "0/2"},
      "dev-libs/p-1": p, "dev-libs/q-1": {"EAPI": "8", "RDEPEND": ">=dev-libs/a-2"}}
case(runs=[(["dev-libs/p", "dev-libs/q"], {"--usepkg": True}),
           (["dev-libs/q", "dev-libs/p"], {"--usepkg": True, "--backtrack": 1})],
     ebuilds=eb, binpkgs={"dev-libs/p-1": pb, "dev-libs/a-1": {"EAPI": "8", "SLOT": "0/1"}})
