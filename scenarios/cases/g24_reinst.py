"""Reinstall of the same version: does the old instance's removal share the new build directory?"""
import sys, re, types, subprocess; sys.path.insert(0, "scenarios"); from merge import *
import merge
B = r'''
S="${WORKDIR}"
src_install() { dodir /usr/share/a; }
pkg_preinst() { echo "new-state" > "${T}/state"; elog "elog from preinst"; }
pkg_prerm() { echo "old-prerm" > "${T}/state"; echo "prerm T=${T}" >> "${EROOT}/log"; }
pkg_postrm() { echo "postrm T=${T}" >> "${EROOT}/log"; }
pkg_postinst() { echo "postinst state=$(cat "${T}/state" 2>&1) T=${T} WORKDIR=$(stat -c %a "${WORKDIR}" 2>&1)" >> "${EROOT}/log"; }
'''
U = ["=dev-libs/a-1", "--color=n"]
merge_case("reinstall same version", [U, U], {"dev-libs/a-1": {"BODY": B}}, show=["/log"])
for s in merge._RESULTS[-1]["portage"], merge._RESULTS[-1]["portuale"]:
    print(s["files"].get("/log"))

def body(tag):
    return ('S="${WORKDIR}"\nsrc_install() { dodir /usr/share/a; }\n'
            'pkg_preinst() { SAVED="saved-by-preinst-' + tag + '"; }\n'
            'pkg_prerm() { SAVED="clobbered-by-old-prerm"; }\n'
            'pkg_postinst() { echo "postinst-code=' + tag + ' SAVED=${SAVED-unset}" >> "${EROOT}/log"; }\n')
def newer(root):
    import os
    p = os.path.dirname(root) + "/repo/dev-libs/a/a-1.ebuild"
    t = open(p).read().replace("-V1", "-V2").replace("=V1", "=V2")
    open(p, "w").write(t)
merge_case("reinstall of an edited ebuild", [U, newer, U], {"dev-libs/a-1": {"BODY": body("V1")}}, show=["/log"])
for s in merge._RESULTS[-1]["portage"], merge._RESULTS[-1]["portuale"]:
    print(s["files"].get("/log"))
