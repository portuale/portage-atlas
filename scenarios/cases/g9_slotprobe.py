import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
eb = {"dev-libs/a-1": {"EAPI": "8", "RDEPEND": "dev-libs/b:="},
      "dev-libs/b-1": {"EAPI": "8", "SLOT": "0/2"}}
inst = {"dev-libs/b-1": {"EAPI": "8", "SLOT": "0/1"}}
which = sys.argv[1]
U = {"--update": True, "--deep": True}
if which == "control":
    case(ebuilds=eb, installed=inst, runs=[(["dev-libs/a"], {}), (["dev-libs/a"], {"--backtrack": 0}),
         (["dev-libs/a"], {"--exclude": ["dev-libs/b"]}), (["dev-libs/a"], {"--rebuild-if-new-slot": "n"}),
         (["dev-libs/a"], {"--ignore-built-slot-operator-deps": "y"})])
if which == "mask":
    case(ebuilds=eb, installed=inst, user_config={"package.mask": ("=dev-libs/b-1",)},
         runs=[(["dev-libs/a"], {}), (["dev-libs/a"], U)])
if which == "kw":
    eb["dev-libs/b-1"]["KEYWORDS"] = "~x86"
    case(ebuilds=eb, installed=inst, runs=[(["dev-libs/a"], {}), (["dev-libs/a"], U)])
