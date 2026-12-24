import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
import os; os.environ["G8_SHOW"] = "1"
e = lambda **k: dict({"EAPI": "8"}, **k)
for fav in (["dev-libs/a::test_repo"], []):
    resume(["dev-libs/a-1"], favorites=fav, label="repo from favorites",
           ebuilds={"dev-libs/a-1::test_repo": e(IUSE="fromtestrepo"), "dev-libs/a-1::zz_overlay": e(IUSE="fromoverlay")},
           repo_configs={"zz_overlay": {"layout.conf": ()}},
           user_config={"repos.conf": ("[zz_overlay]", "priority = 50")})
