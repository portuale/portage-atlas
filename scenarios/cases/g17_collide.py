import sys, os; sys.path.insert(0, "scenarios"); from merge import *

def inst(body):
    return {"BODY": 'S="${WORKDIR}"\nsrc_install() {\n' + body + '\n}'}

def put(rel, text="stray"):
    def f(root):
        os.makedirs(os.path.dirname(root + rel), exist_ok=True)
        open(root + rel, "w").write(text + "\n")
    f.__name__ = "put " + rel
    return f

EMERGE = lambda *a: [*a, "--color=n"]
stray = inst('dodir /usr/share/x; echo new > "${ED}/usr/share/x/f"')
CP = 'FEATURES="${FEATURES} collision-protect"\n'
only = sys.argv[1:] 
def want(n): return not only or n in only

if want("ignore"):
    merge_case("COLLISION_IGNORE", [put("/usr/share/x/f"), EMERGE("=dev-libs/a-1")], {"dev-libs/a-1": stray},
               make_conf=CP + 'COLLISION_IGNORE="/usr/share/x/f"\n', show=["/usr/share/x/f"])
if want("ignorectl"):
    merge_case("control: no COLLISION_IGNORE", [put("/usr/share/x/f"), EMERGE("=dev-libs/a-1")], {"dev-libs/a-1": stray},
               make_conf=CP, show=["/usr/share/x/f"])
if want("internal"):
    def usrmerge(root):
        os.makedirs(root + "/usr/lib"); os.symlink("lib", root + "/usr/lib64")
    merge_case("internal collision lib/lib64", [usrmerge, EMERGE("=dev-libs/a-1")],
        {"dev-libs/a-1": inst('dodir /usr/lib /usr/lib64; echo one > "${ED}/usr/lib/f"; echo two > "${ED}/usr/lib64/f"')},
        show=["/usr/lib/f"])
if want("despite"):
    merge_case("unowned collision, default FEATURES", [put("/usr/share/x/f"), EMERGE("=dev-libs/a-1")], {"dev-libs/a-1": stray})
if want("owned"):
    merge_case("owned collision, default FEATURES", [EMERGE("=dev-libs/a-1"), EMERGE("=dev-libs/b-1")],
               {"dev-libs/a-1": stray, "dev-libs/b-1": stray})
if want("notdir"):
    merge_case("file of a, b needs a directory there", [EMERGE("=dev-libs/a-1"), EMERGE("=dev-libs/b-1")],
               {"dev-libs/a-1": inst('dodir /usr/share; echo a > "${ED}/usr/share/x"'), "dev-libs/b-1": stray})
if want("empty"):
    merge_case("EMPTY_ABORT", [EMERGE("=dev-libs/a-1"), EMERGE("=dev-libs/a-2")],
               {"dev-libs/a-1": stray, "dev-libs/a-2": inst(':')}, make_conf='PORTAGE_PACKAGE_EMPTY_ABORT="1"\n')
if want("suid"):
    def hl(root):
        os.link(root + "/usr/bin/s", root + "/evil")
    merge_case("suid hardlink outside package", [EMERGE("=dev-libs/a-1"), hl, EMERGE("=dev-libs/a-2")],
               {"dev-libs/a-1": inst('dodir /usr/bin; echo 1 > "${ED}/usr/bin/s"; fperms 4755 /usr/bin/s'),
                "dev-libs/a-2": inst('dodir /usr/bin; echo 2 > "${ED}/usr/bin/s"; fperms 4755 /usr/bin/s')})
if want("pyc"):
    body = 'dodir /lib/modules/6; echo "$PN" > "${ED}/lib/modules/6/modules.order"; dodir /usr/share/py; echo "$PN" > "${ED}/usr/share/py/m.pyc"'
    merge_case("default COLLISION_IGNORE, two owners", [EMERGE("=dev-libs/a-1"), EMERGE("=dev-libs/b-1")],
               {"dev-libs/a-1": inst(body), "dev-libs/b-1": inst(body)}, show=["/usr/share/py/m.pyc"])
if want("notdirprint"):
    merge_case("file of a, b needs a directory", [EMERGE("=dev-libs/a-1"), EMERGE("=dev-libs/b-1"), EMERGE("=dev-libs/c-1")],
               {"dev-libs/a-1": inst('dodir /usr/share; echo a > "${ED}/usr/share/x"'), "dev-libs/b-1": stray, "dev-libs/c-1": stray},
               make_conf='FEATURES="${FEATURES} -protect-owned"\n', show=["/usr/share/x", "/usr/share/x/f", "/usr/share/x.backup.0000/f", "/usr/share/x.backup.0000"])
