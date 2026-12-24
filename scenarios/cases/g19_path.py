import sys
sys.path.insert(0, "scenarios"); from merge import *
def m(*a): return ["-1", "--nodeps", *a, "--color=n"]
def envd(line): return {"BODY": 'S="${WORKDIR}"\nsrc_install() { mkdir -p "${D}/etc/env.d"; echo \'' + line + '\' > "${D}/etc/env.d/50p"; }'}
pl = {"BODY": 'S="${WORKDIR}"\nsrc_compile() { echo "PATH=$PATH"; }\nsrc_install() { insinto /usr/share/x; echo y > y; doins y; }'}
for label, line in (("opt-only", 'PATH="/opt/bin"'), ("rootpath", 'ROOTPATH="/opt/bin"'), ("control", 'FOOPATH="/opt/bin"')):
    merge_case(label, [m("=app-misc/e-1"), m("=app-misc/pl-1"), m("=app-misc/pl-1")], {"app-misc/e-1": envd(line), "app-misc/pl-1": pl})
