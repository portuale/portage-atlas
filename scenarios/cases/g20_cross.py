import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
body = '''S="${WORKDIR}"
src_install() { insinto /usr/share/${PN}; echo ${PF} > "f ${PF}"; doins "f ${PF}"; dosym "f ${PF}" /usr/share/${PN}/l; keepdir /var/lib/${PN}; insinto /etc; newins "f ${PF}" g20x-${PN}.conf; }
pkg_prerm() { echo "prerm ${PF} ${MYV} repl=${REPLACED_BY_VERSION}" >> "${EROOT}/log"; }
pkg_postrm() { echo "postrm ${PF} ${MYV}" >> "${EROOT}/log"; }
pkg_preinst() { echo "preinst ${PF} repl=${REPLACING_VERSIONS}" >> "${EROOT}/log"; }
MYV=saved'''
E = {"dev-libs/g20xa-1": pkg(body=body, slot="0/1"), "dev-libs/g20xa-2": pkg(body=body, slot="0/2"),
     "dev-libs/g20xb-1": pkg("dev-libs/g20xa:=", body=body), "dev-libs/g20xc-1": pkg(body=body)}
def edit(root):
    open(root + "/etc/g20x-g20xa.conf", "w").write("modified by user\n")
for label, ops in [("upgrade, rebuild", [["dev-libs/g20xa", C]]),
                   ("unmerge", [["--unmerge", "dev-libs/g20xa", C]]),
                   ("depclean", [["--depclean", C]]),
                   ("update world", [["-uDN", "@world", C]])]:
    merge_case("cross-db " + label, [["=dev-libs/g20xa-1", C], ["dev-libs/g20xb", C], ["--oneshot", "dev-libs/g20xc", C], edit, swap, swap_dummy] if False else
        [["=dev-libs/g20xa-1", C], ["dev-libs/g20xb", C], ["--oneshot", "dev-libs/g20xc", C], edit, swap, *ops, cat("/log", "/etc/g20x-g20xa.conf", "/var/lib/portage/world")], E)
