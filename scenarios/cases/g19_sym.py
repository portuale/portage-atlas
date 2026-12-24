import os, sys
sys.path.insert(0, "scenarios"); from merge import *
def m(*a): return ["-1", "--nodeps", *a, "--color=n"]
def pkg(body): return {"BODY": 'S="${WORKDIR}"\nsrc_install() {\n' + body + "\n}"}
def ln(t):
    def f(r):
        os.remove(r + "/etc/l"); os.symlink(t, r + "/etc/l")
    f.__name__ = "ln_" + t; return f
S = {"dev-libs/a-1": pkg("mkdir -p \"${D}/etc\"; echo one > \"${D}/etc/t\"; dosym t /etc/l"),
     "dev-libs/a-2": pkg("mkdir -p \"${D}/etc\"; echo two > \"${D}/etc/u\"; dosym u /etc/l; echo one > \"${D}/etc/t\"")}
for label, tgt in (("user-dangling", "mine"), ("user-existing", "/etc/passwd")):
    merge_case(label, [m("=dev-libs/a-1"), ln(tgt), m("=dev-libs/a-2")], S, 'CONFIG_PROTECT="/etc"\n', show=("/etc/l", "/etc/._cfg0000_l"))
