import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
e = lambda **k: dict({"EAPI": "8"}, **k)
case(ebuilds={"dev-libs/a-2": e()}, installed={"dev-libs/a-1": e()}, world=["dev-libs/a"],
      runs=[(["world"], {"--update": True}), (["@world"], {"--update": True})])
