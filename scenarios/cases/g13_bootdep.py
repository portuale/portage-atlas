import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# The package that needs the temporary build asks for the very flag that build turns off.
# Variants: need (b DEPEND a[x]), plain (control: b DEPEND a), top (a consumer outside the cycle).
E = {"EAPI": "8"}
mode = sys.argv[1] if len(sys.argv) > 1 else "need"
eb = {"dev-libs/a-1": dict(E, IUSE="+x", DEPEND="x? ( dev-libs/b )"),
      "dev-libs/b-1": dict(E, DEPEND="dev-libs/a" if mode != "need" else "dev-libs/a[x]")}
atom = "dev-libs/a"
if mode == "top":
    eb["dev-libs/top-1"] = dict(E, RDEPEND="dev-libs/a")
    atom = "dev-libs/top"
case(runs=[([atom], {}), ([atom], {"--cycle-break": "y"})], ebuilds=eb)
