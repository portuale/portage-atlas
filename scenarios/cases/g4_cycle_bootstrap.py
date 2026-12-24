import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
ebs = {"dev-libs/ft-1": {"EAPI": "8", "IUSE": "+hb", "DEPEND": "hb? ( dev-libs/harf )"},
       "dev-libs/harf-1": {"EAPI": "8", "DEPEND": "dev-libs/ft"}}
# the user set hb in package.use; default --cycle-break (not given)
case(ebuilds=ebs, user_config={"package.use": ("dev-libs/ft hb",)}, runs=[(["dev-libs/harf"], {})])
