import sys, os, glob, shutil; sys.path.insert(0, "scenarios")
import merge as M

# merge_case() that can also run emaint / sestante steps (the bed only knows ebuild and portageq).
src = open("scenarios/merge.py").read().replace('cmd = [os.path.join(BIN, argv[0])]', 'cmd = ([os.path.join(BIN, "sestante"), "emaint"] if argv[0] == "emaint" else [os.path.join(BIN, argv[0])])').replace('("ebuild", "portageq")', '("ebuild", "portageq", "emaint")')
ns = {"__file__": os.path.abspath("scenarios/merge.py"), "__name__": "merge21"}
# NOROOT=1: emaint runs with ROOT unset (the PKGDIR of the case is absolute, so nothing else is touched);
# sestante emaint without --fix only reads, with --fix it writes only the case's Packages.
if os.environ.get("G21_NOROOT"):
    src = src.replace("        if self.who == \"portage\":", "        if argv[0] == \"emaint\":\n            env.pop(\"ROOT\")\n        if self.who == \"portage\":")
exec(compile(src, "merge21", "exec"), ns)
merge_case = ns["merge_case"]

def A(v="1", body_extra="", **kw):
    return {"BODY": 'S="${WORKDIR}"\nsrc_install() { echo %s > "${T}/f"; insinto /usr/share/a; newins "${T}/f" f%s; }\n%s' % (v, v, body_extra), **kw}

def d(root): return os.path.dirname(root)
def pk(root): return d(root) + "/pkgdir"
def side(root): return os.path.basename(d(root))[6:14]
def files(root):
    p = pk(root)
    print("  ", side(root), sorted(os.path.relpath(os.path.join(b, f), p) for b, _, fs in os.walk(p) for f in fs))
def index(root):
    p = pk(root) + "/Packages"
    if not os.path.exists(p):
        print("  ", side(root), "no Packages"); return
    blocks = open(p).read().strip().split("\n\n")
    hdr = [l.split(":")[0] for l in blocks[0].splitlines()]
    print("  ", side(root), "header keys", hdr)
    for b in blocks[1:]:
        print("     ", " | ".join(l for l in b.splitlines() if l.split(":")[0] in ("CPV", "PATH", "BUILD_ID", "SLOT", "REPO", "USE", "IUSE", "RDEPEND", "EAPI", "KEYWORDS", "CHOST", "PROVIDES")), "| keys", sorted(l.split(":")[0] for l in b.splitlines()))
