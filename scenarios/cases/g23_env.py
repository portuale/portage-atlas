import sys; from g23_lib import *
show = r'''echo "@@ $1 A=${MYA:-unset} B=${MYB:-unset} E=${MYE:-unset} arr=${MYARR[*]-unset} fn=$(type -t myfn) um=$(umask) x=$(shopt -q extglob && echo ext) ng=$(shopt -q nullglob && echo null) f=$([[ -o noglob ]] && echo noglob)"'''
BODY = r'''S="${WORKDIR}"
MYG=global
s() { ''' + show + r'''; }
pkg_pretend() { MYE=pretendvar; s pretend; }
pkg_setup() { s setup; MYA=fromsetup; export MYB=exp; declare -a MYARR=(1 2); eval 'myfn() { :; }'; umask 007; shopt -s nullglob; }
src_unpack() { s unpack; MYA=fromunpack; local zz=1; }
src_compile() { s compile; readonly MYE=ro; >created; stat -c "@@ created %a" created; cd /; }
src_install() { s install; echo "@@ pwd=${PWD##*/}"; insinto /usr/s; echo x >x; doins x; >plain; insinto /usr/s; doins plain; mkdir -p "${D}/usr/d"; >"${D}/usr/d/f"; }
pkg_preinst() { s preinst; MYA=frompreinst; }
pkg_postinst() { s postinst; }
pkg_prerm() { s prerm; MYA=fromprerm; }
pkg_postrm() { s postrm; }'''
B = ["=dev-libs/a-1", "--color=n", "--quiet-build=n"]
merge_case("env persistence", [B, ["--unmerge", "dev-libs/a", "--color=n"]], {"dev-libs/a-1": {"BODY": BODY}}, show=["/usr/s/x", "/usr/d/f", "/usr/d", "/usr/s/plain"])
merge_case("env persistence, binpkg", [[*B, "-B"], [*B, "-K"]], {"dev-libs/a-1": {"BODY": BODY}}, show=["/usr/s/x", "/usr/d/f", "/usr/d"])
def um(label, mc=""):
    merge_case(label, [B], {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\nsrc_install() { echo "@@ um=$(umask)"; dodir /usr/d; >f; insinto /usr/s; doins f; mkdir "${D}/usr/m"; >"${D}/usr/m/g"; }'}}, make_conf=mc, show=["/usr/d", "/usr/m", "/usr/m/g", "/usr/s/f"])
import os
os.umask(0o077); um("caller umask 077"); os.umask(0o002); um("caller umask 002"); os.umask(0o022)
