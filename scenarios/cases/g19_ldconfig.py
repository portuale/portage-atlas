import os, sys
sys.path.insert(0, "scenarios"); from merge import *
def m(*a): return ["-1", "--nodeps", *a, "--color=n"]
def fake(r):  # logs next to ROOT's own var/tmp only
    os.makedirs(r + "/sbin", exist_ok=True)
    with open(r + "/sbin/ldconfig", "w") as f: f.write('#!/bin/sh\necho "$@" >> "$3/ldconfig.calls"\n')
    os.chmod(r + "/sbin/ldconfig", 0o755)
pl = {"BODY": 'S="${WORKDIR}"\nsrc_install() { if [[ ${PN} == a ]]; then insinto /usr/lib; else insinto /usr/share/x; fi; echo y > ${PN}; doins ${PN}; }'}
c = {"BODY": pl["BODY"]}
merge_case("ldconfig", [fake, m("=app-misc/a-1"), m("=app-misc/b-1"), m("=app-misc/c-1"), ["--unmerge", "app-misc/a", "--color=n"]], {"app-misc/a-1": pl, "app-misc/b-1": pl, "app-misc/c-1": c}, show=("/ldconfig.calls",))
