import sys; sys.path.insert(0, "scenarios"); from merge import *

D = lambda x, **k: {"DEPEND": x, "RDEPEND": "", **k}
body = 'S="${WORKDIR}"\npkg_setup() { einfo "BUILD ${PN} USE=[${USE}]"; }\nsrc_install() { insinto /usr/share/${PN}; echo "USE=${USE}" > "${T}/u"; doins "${T}/u"; }'
def run(label, eb, args, **kw):
    merge_case(label, [[*args, "--color=n"]], eb, show=["/usr/share/a/u", "/var/db/pkg/dev-libs/a-1/USE", "/var/db/pkg/dev-libs/a-1/REQUIRED_USE"], **kw)

run("required-use merge", {"dev-libs/a-1": D("x? ( dev-libs/b )", IUSE="+x y", REQUIRED_USE="^^ ( x y )", BODY=body), "dev-libs/b-1": D("dev-libs/a", BODY=body)}, ["dev-libs/a"])
run("plain merge", {"dev-libs/a-1": D("x? ( dev-libs/b )", IUSE="+x", BODY=body), "dev-libs/b-1": D("dev-libs/a", BODY=body)}, ["dev-libs/a"])
run("control: masked alternative without a cycle", {"dev-libs/a-1": D("|| ( dev-libs/m dev-libs/b )"), "dev-libs/m-1": D("", KEYWORDS="~x86"), "dev-libs/b-1": D("")}, ["dev-libs/a", "-pv"])
