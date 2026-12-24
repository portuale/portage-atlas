import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# c build-depends on b, b on a. Does rebuilding b also rebuild c?
d = lambda x: {"EAPI": "8", "DEPEND": x, "RDEPEND": x} if x else {"EAPI": "8"}
eb = {"dev-libs/a-1": d(""), "dev-libs/a-2": d(""), "dev-libs/b-1": d("dev-libs/a"),
      "dev-libs/c-1": d("dev-libs/b"), "dev-libs/d-1": d("dev-libs/c")}
inst = {k: v for k, v in eb.items() if k != "dev-libs/a-2"}
case(runs=[(["dev-libs/a"], {"--rebuild-if-unbuilt": True}),
           (["@world"], {"--update": True, "--deep": True, "--rebuild-if-unbuilt": True}),
           (["@world"], {"--update": True, "--deep": True})],
     ebuilds=eb, installed=inst, world=["dev-libs/d"])
