import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# A new package whose || has an installed alternative that was removed from the tree (or masked).
E = {"EAPI": "8"}
mode = sys.argv[1] if len(sys.argv) > 1 else "gone"
ebuilds = {"dev-libs/b-1": E, "dev-libs/q-1": dict(E, RDEPEND="|| ( dev-libs/a dev-libs/b )")}
uc = {}
if mode != "gone":
    ebuilds["dev-libs/a-1"] = E
if mode == "mask":
    uc["package.mask"] = ("dev-libs/a",)
case(runs=[(["dev-libs/q"], {}), (["dev-libs/q"], {"--update": True, "--deep": True})],
     ebuilds=ebuilds, user_config=uc, installed={"dev-libs/a-1": E})
