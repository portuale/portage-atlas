import sys, os, glob; sys.path.insert(0, "scenarios"); from merge import *

def inst(body, **kw):
    return dict({"BODY": 'S="${WORKDIR}"\nsrc_install() {\n' + body + '\n}'}, **kw)
def E(a, *x): return [a, "--color=n", *x]
only = sys.argv[1:]
def case(name, label, steps, eb, **kw):
    if not only or name in only: merge_case(label, steps, eb, **kw)

def conf(v, p="/etc/a.conf"): return inst(f'dodir /etc; echo {v} > "${{ED}}{p}"')
EB = {"dev-libs/a-1": conf("one"), "dev-libs/a-2": conf("two"), "dev-libs/a-3": conf("two")}
def W(text, p="/etc/a.conf"):
    def f(root): open(root + p, "w").write(text + "\n")
    f.__name__ = f"write {text} {p}"; return f
def rmf(p):
    def f(root):
        for q in glob.glob(root + p): os.unlink(q)
    f.__name__ = "rm " + p; return f
SHOW = ["/etc/a.conf", "/etc/._cfg0000_a.conf", "/etc/._cfg0001_a.conf", "/var/lib/portage/config"]
U = E("=dev-libs/a-1")
V = E("=dev-libs/a-2")

case("noconfmem", "--noconfmem re-offers", [U, W("user"), V, rmf("/etc/._cfg*"), V, rmf("/etc/._cfg*"), E("=dev-libs/a-2", "--noconfmem")], EB, show=SHOW)
case("accept", "accepted update then same again (confmem removal)", [U, W("user"), V, rmf("/etc/._cfg*"), W("two"), V, W("user"), E("=dev-libs/a-3")], EB, show=SHOW)
case("downgrade", "downgrade ignores confmem", [U, W("user"), V, rmf("/etc/._cfg*"), U, V], EB, show=SHOW)
case("deleted", "user deleted a config file", [U, rmf("/etc/a.conf"), V], EB, show=SHOW)
case("modifiedflag", "config-protect-if-modified, unmodified", [U, V], EB, show=SHOW)
case("unowned", "unowned existing config", [lambda r: (os.makedirs(r+"/etc"), open(r+"/etc/a.conf","w").write("user\n")), U], EB, show=SHOW)
case("keep", "empty .keep file in protected dir", [lambda r: (os.makedirs(r+"/etc"), open(r+"/etc/.keep_a","w").write("user\n")), U],
     {"dev-libs/a-1": inst('dodir /etc; : > "${ED}/etc/.keep_a"')}, show=["/etc/.keep_a", "/etc/._cfg0000_.keep_a"])
case("single", "CONFIG_PROTECT names one file", [U, W("user", "/opt/a.conf"), V],
     {"dev-libs/a-1": inst('dodir /opt; echo one > "${ED}/opt/a.conf"'), "dev-libs/a-2": inst('dodir /opt; echo two > "${ED}/opt/a.conf"')},
     make_conf='CONFIG_PROTECT="/opt/a.conf"\n', show=["/opt/a.conf", "/opt/._cfg0000_a.conf"])
def lnk(t): return inst(f'dodir /etc; echo 1 > "${{ED}}/etc/t1"; echo 2 > "${{ED}}/etc/t2"; dosym {t} /etc/l')
def relink(t):
    def f(root): os.unlink(root+"/etc/l"); os.symlink(t, root+"/etc/l")
    f.__name__="relink " + t; return f
case("symlink", "protected symlink changed by user", [U, relink("mine"), V, rmf("/etc/._cfg*"), V, E("=dev-libs/a-2", "--noconfmem")],
     {"dev-libs/a-1": lnk("t1"), "dev-libs/a-2": lnk("t2")}, show=["/etc/l", "/etc/._cfg0000_l"])
def file2l(root):
    os.unlink(root+"/etc/a.conf"); os.symlink("mine", root+"/etc/a.conf"); open(root+"/etc/mine","w").write("two\n")
case("usersymlink", "user replaced config by a symlink whose content equals the new file", [U, file2l, V], EB, show=SHOW)
def cfgexists(root):
    open(root+"/etc/._cfg0000_a.conf","w").write("two\n")
case("existingcfg", "._cfg with the same content already pending", [U, W("user"), cfgexists, V], EB, show=SHOW)
