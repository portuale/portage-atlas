import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
e = lambda **k: dict({"EAPI": "8"}, **k)
case(ebuilds={"dev-libs/masked-1": e(KEYWORDS="~x86"), "dev-libs/a-1": e()},
      runs=[(["dev-libs/masked"], {"--update-if-installed": True}),
            (["dev-libs/masked"], {})])
