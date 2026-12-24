import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
body = '''S="${WORKDIR}"
src_install() { insinto /usr/share/${PN}; echo ${PF} > f; doins f; dosym f /usr/share/${PN}/l; keepdir /var/lib/${PN}; insinto /etc; newins f ${PN}.conf; }
pkg_setup() { echo "setup ${MERGE_TYPE} ${EBUILD_PHASE} ${REPLACING_VERSIONS}" >> "${T}/s"; }
pkg_preinst() { mkdir -p "${ED}/var/x"; echo "pre ${MERGE_TYPE} A=${A} SLOT=${SLOT} PV=${PV} REP=${REPLACING_VERSIONS}" > "${ED}/var/x/pre"; }
pkg_postinst() { echo "post ${MERGE_TYPE} ${MYVAR}" > "${EROOT}/var/post.${PN}"; }
MYVAR=saved'''
for fmt in ("gpkg", "xpak"):
    E = {"dev-libs/a-1": pkg(body=body, slot="0/3"), "dev-libs/b-1": pkg("dev-libs/a:=", body=body)}
    merge_case("buildpkg " + fmt, [["--buildpkg", "dev-libs/b", C], pkgdir,
        ["--unmerge", "dev-libs/a", "dev-libs/b", C],
        remove("/etc/a.conf", "/etc/b.conf", "/var/post.a", "/var/post.b", "/var/x"),
        ["--usepkgonly", "dev-libs/b", C],
        ["quickpkg", "dev-libs/a", "--include-config=y"], pkgdir,
        ], E, make_conf=f'BINPKG_FORMAT="{fmt}"\n',
        show=["/var/x/pre", "/var/post.a", "/var/db/pkg/dev-libs/b-1/RDEPEND"])
