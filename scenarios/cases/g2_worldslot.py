import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
I = {"EAPI": "8", "SLOT": "2"}
print("###### world atom a:2, installed ebuild moved to SLOT 3")
case(ebuilds={"dev-libs/a-2": {"EAPI": "8", "SLOT": "3"}}, installed={"dev-libs/a-2": I}, world=["dev-libs/a:2"],
     runs=[(["@world"], {"--update": True, "--deep": True})])
print("###### control: no ebuild")
case(ebuilds={"dev-libs/o-1": {"EAPI": "8"}}, installed={"dev-libs/a-2": I}, world=["dev-libs/a:2"],
     runs=[(["@world"], {"--update": True, "--deep": True})])
