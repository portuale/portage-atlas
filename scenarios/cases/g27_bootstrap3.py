import sys; sys.path.insert(0, "scenarios"); from merge import *

D = lambda x, **k: {"DEPEND": x, "RDEPEND": "", **k}
body = 'S="${WORKDIR}"\npkg_setup() { einfo "BUILD ${PN} USE=[${USE}]"; }'
eb = {"dev-libs/a-1": D("x? ( dev-libs/b )", IUSE="+x", BODY=body), "dev-libs/b-1": D("dev-libs/a", BODY=body)}
for o in ([], ["--cycle-break=y"], ["--cycle-break=n"]):
    merge_case("two-cycle " + " ".join(o), [["dev-libs/a", "--color=n", *o]], eb)
eb3 = {"dev-libs/a-1": D("dev-libs/b", BODY=body), "dev-libs/b-1": D("dev-libs/c", BODY=body), "dev-libs/c-1": D("z? ( dev-libs/a )", IUSE="+z", BODY=body)}
merge_case("three-cycle", [["dev-libs/a", "--color=n", "--cycle-break=y"]], eb3)
