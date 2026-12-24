import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
eb = {"dev-libs/a-1": {"EAPI": "8", "IUSE": "+x", "DEPEND": "x? ( dev-libs/b )"}, "dev-libs/b-1": {"EAPI": "8", "DEPEND": "dev-libs/a"}}
case(ebuilds=eb, runs=[(["dev-libs/a"], {}), (["dev-libs/a"], {"--cycle-break": "n"})])
