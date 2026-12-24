import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# p-1 moved from SLOT 0/1 to 0/2 without a revbump; a is new, d is installed and bound to 0/1.
case(ebuilds={"dev-libs/p-1": {"EAPI": "8", "SLOT": "0/2"},
              "dev-libs/a-1": {"EAPI": "8", "RDEPEND": "dev-libs/p:="},
              "dev-libs/d-1": {"EAPI": "8", "RDEPEND": "dev-libs/p:="}},
     installed={"dev-libs/p-1": {"EAPI": "8", "SLOT": "0/1"},
                "dev-libs/d-1": {"EAPI": "8", "RDEPEND": "dev-libs/p:0/1="}},
     world=["dev-libs/d"],
     runs=[(["dev-libs/a"], {}), (["dev-libs/a"], {"--update": True, "--deep": True})])
