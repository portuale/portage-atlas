import sys, os; sys.path.insert(0, "scenarios"); from merge import *

def ph(pv, die=""):
    body = 'S="${WORKDIR}"\nsrc_install() { dodir /usr/share/a; echo %s > "${ED}/usr/share/a/f%s"; }\n' % (pv, pv)
    for p in ("setup", "preinst", "postinst", "prerm", "postrm"):
        body += ('pkg_%s() { echo "%s %s ${REPLACING_VERSIONS-unset} ${REPLACED_BY_VERSION-unset} old=$(ls "${EROOT}/usr/share/a" 2>/dev/null | tr \'\\n\' ,)" >> "${EROOT}/phases"; %s; }\n'
                 % (p, pv, p, 'die boom' if die == p else ':'))
    return {"BODY": body}
def E(*a): return [*a, "--color=n"]
def show(root): print(open(root + "/phases").read() if os.path.exists(root + "/phases") else "(no phases)", "--end", root.split("merge-")[1].split("/")[0])
only = sys.argv[1:]
def case(name, label, steps, eb, **kw):
    if not only or name in only: merge_case(label, steps, eb, **kw)

U, V = E("=dev-libs/a-1"), E("=dev-libs/a-2")
case("order", "phase order on upgrade, reinstall, unmerge", [U, V, show, V, show, E("--unmerge", "dev-libs/a"), show],
     {"dev-libs/a-1": ph(1), "dev-libs/a-2": ph(2)})
for p, where in (("preinst", 2), ("postinst", 2), ("prerm", 1), ("postrm", 1)):
    case("die" + p, f"upgrade where pkg_{p} of a-{where} dies", [U, V, show, E("-p", "dev-libs/a")],
         {"dev-libs/a-1": ph(1, p if where == 1 else ""), "dev-libs/a-2": ph(2, p if where == 2 else "")})
