import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
w = sys.argv[1]
E = lambda **k: {"EAPI": "8", **k}
A = {"--autounmask": True}
def R(dep, **k): return E(RDEPEND=dep, **k)
if w == "requse":
    case(ebuilds={"dev-libs/a-1": R("dev-libs/b[foo]"), "dev-libs/b-1": E(IUSE="foo +bar", REQUIRED_USE="^^ ( foo bar )")},
         runs=[(["dev-libs/a"], A), (["dev-libs/a"], {})])
if w == "requse_two":
    case(ebuilds={"dev-libs/a-1": R("dev-libs/b[foo,-bar]"), "dev-libs/b-1": E(IUSE="foo +bar", REQUIRED_USE="^^ ( foo bar )")},
         runs=[(["dev-libs/a"], A)])
if w == "conflict":
    case(ebuilds={"dev-libs/a-1": R("dev-libs/c dev-libs/d"), "dev-libs/c-1": R("dev-libs/b[foo]"),
                  "dev-libs/d-1": R("dev-libs/b[-foo]"), "dev-libs/b-1": E(IUSE="foo")},
         runs=[(["dev-libs/a"], A), (["dev-libs/a"], {})])
if w == "lateflip":
    case(ebuilds={"dev-libs/b-1": R("foo? ( dev-libs/x )", IUSE="foo"), "dev-libs/a-1": R("dev-libs/b[foo]"),
                  "dev-libs/x-1": R("dev-libs/y[z]"), "dev-libs/y-1": E(IUSE="z")},
         runs=[(["dev-libs/b", "dev-libs/a"], A), (["dev-libs/a", "dev-libs/b"], A)])
if w == "forced":
    case(ebuilds={"dev-libs/a-1": R("dev-libs/b[-foo]"), "dev-libs/b-1": E(IUSE="foo")},
         user_config={}, profile={"package.use.force": ("dev-libs/b foo",)},
         runs=[(["dev-libs/a"], A), (["dev-libs/a"], {})])
if w == "masked":
    case(ebuilds={"dev-libs/a-1": R("dev-libs/b[foo]"), "dev-libs/b-1": E(IUSE="foo")},
         profile={"use.mask": ("foo",)}, runs=[(["dev-libs/a"], A), (["dev-libs/a"], {})])
if w == "requse_old":
    case(ebuilds={"dev-libs/a-1": R("dev-libs/b[foo]"), "dev-libs/b-1": E(IUSE="foo +bar", REQUIRED_USE="^^ ( foo bar )"),
                  "dev-libs/b-0.5": E(IUSE="+foo")},
         runs=[(["dev-libs/a"], A), (["dev-libs/a"], {})])
if w == "chaincycle":
    case(ebuilds={"dev-libs/a-1": R("dev-libs/b"), "dev-libs/b-1": R("dev-libs/c", PDEPEND=""),
                  "dev-libs/c-1": R("dev-libs/m", PDEPEND="dev-libs/d"), "dev-libs/d-1": R("dev-libs/c"),
                  "dev-libs/m-1": E(KEYWORDS="")},
         runs=[(["dev-libs/a"], {}), (["dev-libs/d", "dev-libs/a"], {})])
if w == "conflict_bt":
    case(ebuilds={"dev-libs/a-1": R("dev-libs/c dev-libs/d"), "dev-libs/c-1": R("dev-libs/b[foo]"),
                  "dev-libs/d-1": R("dev-libs/b[-foo]"), "dev-libs/b-1": E(IUSE="foo")},
         runs=[(["dev-libs/a"], {**A, "--autounmask-backtrack": "y"})])
if w == "requse_follow":  # the advice of "requse" applied
    case(ebuilds={"dev-libs/a-1": R("dev-libs/b[foo]"), "dev-libs/b-1": E(IUSE="foo +bar", REQUIRED_USE="^^ ( foo bar )")},
         user_config={"package.use": ("dev-libs/b foo",)}, runs=[(["dev-libs/a"], A)])
