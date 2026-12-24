import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
e = lambda **k: dict({"EAPI": "8"}, **k)
resume(["dev-libs/a-1"], label="installed dep has a broken dep of its own",
       ebuilds={"dev-libs/a-1": e(RDEPEND="dev-libs/b"), "dev-libs/b-1": e(RDEPEND="dev-libs/c"), "dev-libs/c-1": e()},
       installed={"dev-libs/b-1": e(RDEPEND="dev-libs/c")})
resume(["dev-libs/a-1"], label="control: dep of installed dep is installed",
       ebuilds={"dev-libs/a-1": e(RDEPEND="dev-libs/b"), "dev-libs/b-1": e(RDEPEND="dev-libs/c"), "dev-libs/c-1": e()},
       installed={"dev-libs/b-1": e(RDEPEND="dev-libs/c"), "dev-libs/c-1": e()})
resume(["dev-libs/b-1", "dev-libs/a-1"], label="row in list lacks the USE flag a needs",
       ebuilds={"dev-libs/a-1": e(RDEPEND="dev-libs/b[foo]"), "dev-libs/b-1": e(IUSE="foo")})
resume(["dev-libs/a-1"], label="installed dep lacks the USE flag (control)",
       ebuilds={"dev-libs/a-1": e(RDEPEND="dev-libs/b[foo]"), "dev-libs/b-1": e(IUSE="foo")},
       installed={"dev-libs/b-1": e(IUSE="foo")})
resume(["dev-libs/a-1", "dev-libs/c-1"], label="saved order no longer right",
       ebuilds={"dev-libs/a-1": e(DEPEND="dev-libs/c"), "dev-libs/c-1": e()})
resume(["dev-libs/a-1", "dev-libs/c-1"], options={"--exclude": ["dev-libs/c"]}, label="exclude",
       ebuilds={"dev-libs/a-1": e(), "dev-libs/c-1": e()})
resume(["dev-libs/a-1", "dev-libs/c-1"], options={"--skipfirst": True}, label="skipfirst",
       ebuilds={"dev-libs/a-1": e(), "dev-libs/c-1": e(DEPEND="dev-libs/a")})
resume(["dev-libs/a-1"], favorites=["dev-libs/a::test_repo"], label="repo from favorites",
       ebuilds={"dev-libs/a-1::test_repo": e(), "dev-libs/a-1::zz_overlay": e()},
       repo_configs={"zz_overlay": {"layout.conf": ()}},
       user_config={"repos.conf": ("[zz_overlay]", "priority = 50")})
