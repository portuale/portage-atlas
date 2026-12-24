import os, sys
sys.path.insert(0, "scenarios"); from merge import *
def m(*a): return ["-1", "--nodeps", *a, "--color=n"]
def pkg(body): return {"BODY": 'S="${WORKDIR}"\nsrc_install() {\n' + body + "\n}"}
E = {"dev-libs/a-1": pkg('mkdir -p "${D}/etc"; echo one > "${D}/etc/d"'), "dev-libs/a-2": pkg('mkdir -p "${D}/etc/d"; echo two > "${D}/etc/d/x"'),
     "dev-libs/b-1": pkg('mkdir -p "${D}/usr/share"; echo two > "${D}/usr/share/b"')}
def edit(r):
    with open(r + "/etc/d", "w") as f: f.write("mine\n")
def stray(r):
    os.makedirs(r + "/usr/share", exist_ok=True)
    with open(r + "/usr/share/b", "w") as f: f.write("x\n")
for label, mc in (("protected-unmodified", 'CONFIG_PROTECT="/etc"\n'), ("unprotected", 'CONFIG_PROTECT="-*"\n')):
    merge_case(label, [m("=dev-libs/a-1"), m("=dev-libs/a-2")], E, mc)
merge_case("unprotected-edited", [m("=dev-libs/a-1"), edit, m("=dev-libs/a-2")], E, 'CONFIG_PROTECT="-*"\n')
