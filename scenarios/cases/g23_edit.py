import sys, os, time; from g23_lib import *
def edit_ebuild(root):
    p = os.path.dirname(root) + "/repo/dev-libs/a/a-1.ebuild"
    time.sleep(1.2); t = open(p).read().replace("v1", "v2"); open(p, "w").write(t)
def x(root):
    who = "portage " if "merge-portage-" in root else "portuale"
    p = root + "/usr/s/x"
    print("  [%s] /usr/s/x=%r" % (who, open(p).read() if os.path.exists(p) else None))
BODY = 'S="${WORKDIR}"\nsrc_compile() { echo v1 > obj; }\nsrc_install() { echo "@@ install v1"; insinto /usr/s; { echo "install v1"; cat obj; } >x; doins x; }'
E = {"dev-libs/a-1": {"BODY": BODY}}
B = ["=dev-libs/a-1", "--color=n", "--quiet-build=n"]
for feat in ("keepwork", ""):
    merge_case("emerge, edit ebuild, emerge; FEATURES=%s" % feat, [B, edit_ebuild, B, x], E, make_conf='FEATURES="${FEATURES} %s"\n' % feat)
P = "REPO/dev-libs/a/a-1.ebuild"
merge_case("ebuild compile, edit, install, qmerge", [["ebuild", P, "manifest"], ["ebuild", P, "compile"], edit_ebuild, ["ebuild", P, "manifest"], ["ebuild", P, "install"], ["ebuild", P, "qmerge"], x], E)
