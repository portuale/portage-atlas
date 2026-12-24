# one package with a malformed REQUIRED_USE in its newest version, during a world update
import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
e = {"dev-libs/a-1": {"EAPI": "8"}, "dev-libs/a-2": {"EAPI": "8", "IUSE": "f", "REQUIRED_USE": "|| ("},
     "dev-libs/c-1": {"EAPI": "8"}, "dev-libs/c-2": {"EAPI": "8"}}
i = {"dev-libs/a-1": {"EAPI": "8"}, "dev-libs/c-1": {"EAPI": "8"}}
case([(["@world"], {"--update": True, "--deep": True})], ebuilds=e, installed=i, world=["dev-libs/a", "dev-libs/c"])
