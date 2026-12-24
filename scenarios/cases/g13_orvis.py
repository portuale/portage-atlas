import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# || with an installed alternative whose ebuild is masked / keyworded / gone.
E = {"EAPI": "8", "KEYWORDS": "x86"}
mode = sys.argv[1] if len(sys.argv) > 1 else "mask"
ebuilds = {"dev-libs/b-1": E, "dev-libs/p-1": dict(E, RDEPEND="|| ( dev-libs/a dev-libs/b )")}
uc = {}
if mode == "mask":
    ebuilds["dev-libs/a-1"] = E; uc["package.mask"] = ("dev-libs/a",)
elif mode == "kw":
    ebuilds["dev-libs/a-1"] = dict(E, KEYWORDS="~x86")
elif mode == "visible":
    ebuilds["dev-libs/a-1"] = E
case(runs=[(["@world"], {"--update": True, "--deep": True}),
           (["dev-libs/p"], {})],
     ebuilds=ebuilds, user_config=uc,
     installed={"dev-libs/a-1": E, "dev-libs/p-1": dict(E, RDEPEND="|| ( dev-libs/a dev-libs/b )")},
     world=["dev-libs/p"])
