import sys; sys.path.insert(0, "scenarios"); from merge import *

D = lambda x, **k: {"DEPEND": x, "RDEPEND": "", **k}
body = 'S="${WORKDIR}"\npkg_setup() { einfo "BUILD ${PN} USE=[${USE}]"; }'
eb = {"dev-libs/a-1": D("x? ( dev-libs/b )", IUSE="+x y", REQUIRED_USE="^^ ( x y )", BODY=body), "dev-libs/b-1": D("dev-libs/a", BODY=body)}
merge_case("requse cycle-break=y", [["dev-libs/a", "--color=n", "--cycle-break=y"]], eb)
merge_case("requse default", [["dev-libs/a", "--color=n"]], eb)
