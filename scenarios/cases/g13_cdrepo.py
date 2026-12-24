import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# Installed from test_repo, whose ebuild is unchanged; an overlay holds the same version with other deps.
E = {"EAPI": "8"}
mode = sys.argv[1] if len(sys.argv) > 1 else "overlay"
ebuilds = {"dev-libs/a-1::test_repo": dict(E), "dev-libs/b-1": dict(E)}
if mode == "overlay":
    ebuilds["dev-libs/a-1::overlay"] = dict(E, RDEPEND="dev-libs/b")
case(runs=[(["@world"], {"--update": True, "--deep": True, "--changed-deps": "y"}),
           (["@world"], {"--update": True, "--deep": True, "--changed-deps-report": "y"}),
           (["dev-libs/a"], {"--update": True, "--changed-deps": "y"})],
     ebuilds=ebuilds, installed={"dev-libs/a-1::test_repo": dict(E)}, world=["dev-libs/a"])
