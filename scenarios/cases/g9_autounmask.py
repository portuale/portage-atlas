import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
from _emerge.depgraph import depgraph as _D
_orig = _D.display_problems
def _again(self):
    self._dynamic_config._displayed_autounmask = False
    _orig(self)
_D.display_problems = _again
E = lambda **k: {"EAPI": "8", **k}
w = sys.argv[1]
def a(dep): return E(RDEPEND=dep)
A = {"--autounmask": True}
if w == "forms":  # keyword+license+use on non-latest versions
    case(ebuilds={"dev-libs/a-1": a("=dev-libs/k-1 =dev-libs/l-1 =dev-libs/u-1[x]"),
                  "dev-libs/k-1": E(KEYWORDS="~x86"), "dev-libs/k-2": E(KEYWORDS="~x86"),
                  "dev-libs/l-1": E(LICENSE="EULA"), "dev-libs/l-2": E(SLOT="2"),
                  "dev-libs/u-1": E(IUSE="x"), "dev-libs/u-2": E(IUSE="x", SLOT="2")},
         user_config={"make.conf": ('ACCEPT_LICENSE="-EULA"',)},
         runs=[(["dev-libs/a"], A), (["dev-libs/a"], {**A, "--autounmask-unrestricted-atoms": "y"}),
               (["dev-libs/a"], {**A, "--quiet": True}), (["dev-libs/a"], {"--autounmask-write": True, **A})])
if w == "masks":
    case(ebuilds={"dev-libs/a-1": a("dev-libs/m dev-libs/n"), "dev-libs/m-1": E(), "dev-libs/n-1": E(KEYWORDS="")},
         repo_configs={"test_repo": {"package.mask": ("# Dev <d@gentoo.org> (2026-01-01)", "# Broken, bug #1", "dev-libs/m")}},
         runs=[(["dev-libs/a"], A), (["dev-libs/a"], {})])
if w == "two":  # keyword then use on same package, and a REQUIRED_USE break
    case(ebuilds={"dev-libs/a-1": a("dev-libs/b[x]"), "dev-libs/b-1": E(IUSE="x y", REQUIRED_USE="x? ( y )", KEYWORDS="~x86")},
         runs=[(["dev-libs/a"], A), (["dev-libs/a"], {})])
if w == "parentflip":
    case(ebuilds={"dev-libs/a-1": E(IUSE="x", RDEPEND="dev-libs/b[x=]"), "dev-libs/b-1": E(IUSE="x")},
         user_config={"package.use": ("dev-libs/a x",)}, runs=[(["dev-libs/a"], {}), (["dev-libs/a"], {"--autounmask-use": "n"})])
if w == "starstar":
    case(ebuilds={"dev-libs/a-1": a("dev-libs/n"), "dev-libs/n-1": E(KEYWORDS="")}, runs=[(["dev-libs/a"], A)])
if w == "twoctl":
    case(ebuilds={"dev-libs/a-1": a("dev-libs/b[x]"), "dev-libs/b-1": E(IUSE="x y", KEYWORDS="~x86")}, runs=[(["dev-libs/a"], A)])
