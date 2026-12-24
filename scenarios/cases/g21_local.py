import sys, os, glob, shutil; sys.path.insert(0, "scenarios"); from merge import *

E = {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\nsrc_install() { echo a1 > "${T}/f"; insinto /usr/share/a; newins "${T}/f" f; }'},
     "dev-libs/a-2": {"BODY": 'S="${WORKDIR}"\nsrc_install() { echo a2 > "${T}/f"; insinto /usr/share/a; newins "${T}/f" f; }'}}

def pk(root): return os.path.dirname(root) + "/pkgdir"
def ls(root):
    d = pk(root)
    print("  pkgdir", os.path.basename(os.path.dirname(root))[:14], sorted(os.path.relpath(os.path.join(b, f), d) for b, _, fs in os.walk(d) for f in fs))
    p = d + "/Packages"
    if os.path.exists(p):
        print("   index CPVs", [l for l in open(p).read().splitlines() if l.startswith(("CPV", "PATH", "PACKAGES", "BUILD_ID"))])
    else:
        print("   no Packages")
def rm_index(root): os.unlink(pk(root) + "/Packages")
def stash_a2(root):
    """hide a-2 file and restore the index of a-1 only"""
    d = pk(root)
    os.makedirs(os.path.dirname(root) + "/stash", exist_ok=True)
    for f in glob.glob(d + "/dev-libs/**/a-2*", recursive=True):
        shutil.move(f, os.path.dirname(root) + "/stash/" + os.path.basename(f))
def keep_idx(root): shutil.copy(pk(root) + "/Packages", os.path.dirname(root) + "/idx1")
def old_idx(root): shutil.copy(os.path.dirname(root) + "/idx1", pk(root) + "/Packages")
def add_a2(root):
    d = pk(root)
    for f in glob.glob(os.path.dirname(root) + "/stash/*"):
        sub = d + "/dev-libs" + ("/a" if f.endswith(".xpak") else "")
        os.makedirs(sub, exist_ok=True)
        shutil.copy(f, sub)
def garbage(root): open(pk(root) + "/Packages", "w").write("garbage\x00\nnot an index\n")
def empty(root): open(pk(root) + "/Packages", "w").write("")

which = sys.argv[1:] or ["noindex", "handadded", "garbage", "all"]
P = ["-K", "-p", "-v", "--color=n"]
if "noindex" in which:
    merge_case("noindex", [["-B", "=dev-libs/a-1", "--color=n"], rm_index, ls, [*P, "dev-libs/a"], ls], E)
if "handadded" in which:
    merge_case("handadded", [["-B", "=dev-libs/a-1", "--color=n"], keep_idx, ["-B", "=dev-libs/a-2", "--color=n"], old_idx, ls, [*P, "dev-libs/a"], ls], E)
if "garbage" in which:
    merge_case("garbage", [["-B", "=dev-libs/a-1", "--color=n"], garbage, [*P, "dev-libs/a"], ls, empty, [*P, "dev-libs/a"], ls], E)
if "all" in which:
    def to_all(root):
        d = pk(root); os.makedirs(d + "/All", exist_ok=True)
        for f in glob.glob(d + "/dev-libs/**/a-1*", recursive=True):
            shutil.move(f, d + "/All/" + os.path.basename(f))
    merge_case("all-layout", [["-B", "=dev-libs/a-1", "--color=n"], to_all, rm_index, [*P, "dev-libs/a"], ls], E)
