import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# Explicit request to (re)install a package whose installed version has no visible ebuild.
E = {"EAPI": "8", "KEYWORDS": "x86"}
mode = sys.argv[1] if len(sys.argv) > 1 else "kw"
eb = {"dev-libs/a-1": E, "dev-libs/p-1": dict(E, RDEPEND="dev-libs/a")}
uc = {}
if mode == "kw":
    eb["dev-libs/a-1"] = dict(E, KEYWORDS="~x86")
elif mode == "mask":
    uc["package.mask"] = ("dev-libs/a",)
elif mode == "gone":
    del eb["dev-libs/a-1"]
elif mode == "older_kw":   # installed 1 is gone, only a keyworded 2 is left
    del eb["dev-libs/a-1"]; eb["dev-libs/a-2"] = dict(E, KEYWORDS="~x86")
case(runs=[(["dev-libs/a"], {}), (["dev-libs/a"], {"--update": True}), (["dev-libs/p"], {}),
           (["dev-libs/a"], {"--autounmask": "n"})],
     ebuilds=eb, user_config=uc, installed={"dev-libs/a-1": E})
# Control: the same package reached through @world.
case(runs=[(["@world"], {"--update": True, "--deep": True})], ebuilds=eb, user_config=uc,
     installed={"dev-libs/a-1": E}, world=["dev-libs/a"])
