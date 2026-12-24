import os, sys
sys.path.insert(0, "scenarios"); from merge import *
def m(*a): return ["-1", "--nodeps", *a, "--color=n"]
def pkg(body): return {"BODY": 'S="${WORKDIR}"\nsrc_install() {\nmkdir -p "${D}/opt"\n' + body + "\n}"}
E = {"dev-libs/d-1": pkg('mkdir -p "${D}/opt/p"; echo one > "${D}/opt/p/f"'),
     "dev-libs/file-2": pkg(''), "dev-libs/d-2": pkg('echo two > "${D}/opt/p"'), "dev-libs/d-3": pkg('mkdir "${D}/opt/q"; echo q > "${D}/opt/q/g"; dosym q /opt/p'),
     "dev-libs/f-1": pkg('echo one > "${D}/opt/p"'), "dev-libs/f-2": pkg('mkdir "${D}/opt/q"; echo q > "${D}/opt/q/g"; dosym q /opt/p'),
     "dev-libs/f-3": pkg('mkdir -p "${D}/opt/p"; echo n > "${D}/opt/p/f"')}
def keep(r):
    with open(r + "/opt/p/user", "w") as f: f.write("u\n")
merge_case("dir-to-file", [m("=dev-libs/d-1"), m("=dev-libs/d-2")], E)
merge_case("dir-to-file-userfile", [m("=dev-libs/d-1"), keep, m("=dev-libs/d-2")], E)
merge_case("dir-to-symlink", [m("=dev-libs/d-1"), m("=dev-libs/d-3")], E)
merge_case("file-to-symlink", [m("=dev-libs/f-1"), m("=dev-libs/f-2")], E)
merge_case("file-to-dir-otheruse", [m("=dev-libs/f-1"), m("=dev-libs/f-3")], E)
