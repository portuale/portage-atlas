import sys; from g23_lib import *
def eb(body): return {"BODY": 'S="${WORKDIR}"\n' + body}
ebs = {
 "dev-libs/dcompile-1": eb('src_compile() { echo "compiling"; die "boom compile"; }'),
 "dev-libs/dhelper-1": eb('src_install() { doins /nonexistent; echo AFTER; }'),
 "dev-libs/dnonfatal-1": eb('src_install() { nonfatal doins /nonexistent || echo "@@ nonfatal rc=$?"; nonfatal die "soft" ; echo "@@ after nonfatal die"; nonfatal die -n "softn"; echo "@@ after die -n rc=$?"; }'),
 "dev-libs/dsub-1": eb('src_compile() { ( die "in subshell" ); echo AFTER-SUB; }'),
 "dev-libs/dpipe-1": eb('src_compile() { echo x | while read l; do die "in pipe"; done; echo AFTER-PIPE; }'),
 "dev-libs/dsig-1": eb('src_compile() { kill -KILL $BASHPID; }'),
 "dev-libs/dexit-1": eb('src_compile() { exit 0; }\nsrc_install() { echo "@@ install ran"; }'),
 "dev-libs/dfalse-1": eb('src_compile() { false; }'),
 "dev-libs/dsetup-1": eb('pkg_setup() { die "boom setup"; }'),
 "dev-libs/dpretend-1": eb('pkg_pretend() { die "boom pretend"; }'),
 "dev-libs/declass-1": eb('inherit nosuch\nsrc_install() { :; }'),
 "dev-libs/dtop-1": eb('die "boom global"'),
 "dev-libs/dpre-1": eb('pkg_preinst() { die "boom preinst"; }\nsrc_install() { insinto /usr/s; echo x >x; doins x; }'),
 "dev-libs/dpost-1": eb('pkg_postinst() { die "boom postinst"; }\nsrc_install() { insinto /usr/s; echo x >x; doins x; }'),
 "dev-libs/drm-1": eb('pkg_prerm() { die "boom prerm"; }\npkg_postrm() { echo "@@ postrm runs"; die "boom postrm"; }\nsrc_install() { insinto /usr/s; echo y >y; doins y; }'),
 "dev-libs/ok-1": eb('src_install() { insinto /usr/s; echo z >z; doins z; }'),
}
B = ["--color=n"]
for name in sys.argv[1:]:
    steps = [["=dev-libs/%s-1" % name, *B]]
    if name in ("drm",):
        steps.append(["--unmerge", "dev-libs/drm", *B])
    merge_case(name, steps, ebs)
