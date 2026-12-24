import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# a world member listed in package.provided
eb = {"dev-libs/a-1": {"EAPI": "8"}}
case(runs=[(["@world"], {"--update": True, "--deep": True}), (["dev-libs/a"], {})],
     ebuilds=eb, world=["dev-libs/a"], profile={"package.provided": ("dev-libs/a-1",)})
