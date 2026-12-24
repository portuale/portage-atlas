"""Helpers for group 20: scenarios/merge.py plus quickpkg/emaint steps, a database swap and repo edits."""
import os, shutil, sys
_C = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_C, ".."))
import merge
from merge import merge_case

# merge_case prefixes "emerge" unless the first word is "ebuild" or "portageq": add quickpkg and emaint.
_run = merge.Side.run
def run(self, argv):
    if argv[:2] and argv[0] == "emerge" and argv[1] in ("quickpkg", "emaint"):
        argv = argv[1:]
    if self.who == "portuale" and argv[0] == "quickpkg":
        argv = ["sestante", *argv]
    argv = [a.replace("@ROOT@", self.root) for a in argv]
    return _run(self, argv)
merge.Side.run = run

_first = []
def swap(root):
    """Exchange the two ROOTs: afterwards each program works on what the other one wrote."""
    if not _first:
        _first.append(root)
        return
    a = _first.pop()
    t = a + ".swap"
    os.rename(a, t); os.rename(root, a); os.rename(t, root)

def write(rel, text, repo=False):
    def f(root):
        base = os.path.join(os.path.dirname(root), "repo") if repo else root
        p = base + "/" + rel.lstrip("/")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as fh:
            fh.write(text)
    f.__name__ = "write " + rel
    return f

def remove(*rels):
    def f(root):
        for r in rels:
            p = root + r
            if os.path.isdir(p) and not os.path.islink(p):
                shutil.rmtree(p)
            elif os.path.lexists(p):
                os.unlink(p)
    f.__name__ = "remove " + " ".join(rels)
    return f

C = "--color=n"
def pkg(rdepend="", slot="0", body=None, **kw):
    d = {"SLOT": slot, "RDEPEND": rdepend,
         "BODY": body or 'S="${WORKDIR}"\nsrc_install() { insinto /usr/share/${PN}; echo ${PF} > f; doins f; insinto /etc; echo ${PN} > c; newins c ${PN}.conf; }'}
    d.update(kw)
    return d

def pkgdir(root):
    """Print the PKGDIR files and the Packages stanzas of this side."""
    d = os.path.join(os.path.dirname(root), "pkgdir")
    who = root.split("merge-")[1].split("-")[0]
    for base, _, files in sorted(os.walk(d)):
        for f in sorted(files):
            print(f"  {who} PKGDIR {os.path.relpath(base + '/' + f, d)}")
    if os.path.exists(d + "/Packages"):
        for line in open(d + "/Packages").read().splitlines():
            if not line.startswith(("MD5", "SHA1", "SIZE", "MTIME", "TIMESTAMP", "BUILD_TIME", "CHOST", "ACCEPT", "CFLAGS", "CXX", "LDFLAGS", "FEATURES", "IUSE_IMPLICIT", "USE_EXPAND", "ARCH", "ELIBC", "KERNEL", "USERLAND", "CONFIG", "GENTOO", "INSTALL_MASK", "PROFILE", "UTILITY")) and line:
                print(f"  {who}   idx {line}")

def cat(*rels):
    def f(root):
        who = root.split("merge-")[1].split("-")[0]
        base = os.path.dirname(root)
        for r in rels:
            p = root + r
            print(f"  {who} {r}: " + (repr(open(p, errors='replace').read().replace(base, '@')) if os.path.exists(p) else "(absent)"))
    f.__name__ = "cat " + " ".join(rels)
    return f

def vdb(root):
    who = root.split("merge-")[1].split("-")[0]
    print(f"  {who} vdb:", sorted(os.path.relpath(os.path.join(b, d), root + "/var/db/pkg") for b, ds, _ in os.walk(root + "/var/db/pkg") for d in ds if "/" in os.path.relpath(os.path.join(b, d), root + "/var/db/pkg")))

def modes(*rels):
    def f(root):
        who = root.split("merge-")[1].split("-")[0]
        print(f"  {who} modes:", " ".join(f"{r}={oct(os.lstat(root + r).st_mode & 0o7777) if os.path.lexists(root + r) else 'absent'}" for r in rels))
    f.__name__ = "modes"
    return f
