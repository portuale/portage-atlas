import sys, os, time; from g23_lib import *
P = "REPO/dev-libs/a/a-1.ebuild"
BODY = 'S="${WORKDIR}"\nsrc_compile() { echo "@@ compile v1"; }\nsrc_install() { echo "@@ install v1"; insinto /usr/s; echo v1 >x; doins x; }'
def edit_ebuild(root):
    p = os.path.dirname(root) + "/repo/dev-libs/a/a-1.ebuild"
    t = open(p).read().replace("v1", "v2"); time.sleep(1.2); open(p, "w").write(t)
def builddir(root): lsbuild(root, 2)
def go(name, steps, spec={"BODY": BODY}, **kw):
    if not sys.argv[1:] or name in sys.argv[1:]:
        merge_case(name, steps, {"dev-libs/a-1": spec}, **kw)
M_ = ["ebuild", P, "manifest"]
go("edit between phases", [M_, ["ebuild", P, "compile"], edit_ebuild, M_, ["ebuild", P, "install"], ["ebuild", P, "qmerge"]], show=["/usr/s/x"])
go("install twice after merge", [M_, ["ebuild", P, "merge"], ["ebuild", P, "install"], ["ebuild", P, "merge"]])
go("merge leaves builddir", [M_, ["ebuild", P, "merge"], builddir])
go("noclean then emerge", [M_, ["ebuild", P, "compile"], ["=dev-libs/a-1", "--color=n", "--quiet-build=n"], builddir])
go("clean", [M_, ["ebuild", P, "compile"], ["ebuild", P, "clean"], builddir])
go("missing eclass", [["ebuild", P, "compile"]], spec={"BODY": "inherit nosuch"})
go("unknown phase", [M_, ["ebuild", P, "bogus"]])
go("help", [M_, ["ebuild", P, "nofetch"], ["ebuild", P, "fetch", "unpack"]])
go("required use", [M_, ["ebuild", P, "compile"]], spec={"IUSE": "x y", "REQUIRED_USE": "x", "BODY": BODY})
go("masked keywords", [M_, ["ebuild", P, "compile"]], spec={"KEYWORDS": "~x86", "BODY": BODY})
go("force", [M_, ["ebuild", P, "compile"], ["ebuild", "--force", P, "compile"]])
