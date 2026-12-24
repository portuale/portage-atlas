import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
case(ebuilds={"dev-libs/a-1": {"EAPI": "8", "RDEPEND": "dev-libs/b:="}, "dev-libs/b-1": {"EAPI": "8", "SLOT": "0/2"}},
     installed={"dev-libs/b-1": {"EAPI": "8", "SLOT": "0/1"}},
     runs=[(["dev-libs/a"], {"--exclude": ["dev-libs/b"]}), (["dev-libs/a"], {"--rebuild-if-new-slot": "n"}),
           (["dev-libs/a"], {"--ignore-built-slot-operator-deps": "y"})])
