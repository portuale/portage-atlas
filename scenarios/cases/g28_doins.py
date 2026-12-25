import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g28_lib import *
# doins.py pairs: recursion, symlinks, empty dirs, stdin, file over directory, -m options, user xattrs with FEATURES=xattr.
body = '''S="${WORKDIR}"
src_install() {
    mkdir -p t/sub t/empty u; echo "rc $LINENO $?"
    echo 1 > t/a; echo 2 > t/sub/b; ln -s a t/l; ln -s sub t/ld; ln -s nowhere t/broken; chmod 4755 t/a
    insinto /usr/share/r; doins -r t; echo "rc $LINENO $?"
    insinto /usr/share/dot; ( cd t && doins -r . ); echo "rc $LINENO $?"
    insinto /usr/share/s; echo in | newins - std; echo "rc $LINENO $?"
    insopts -m4750; insinto /usr/share/m; doins t/a t/l; echo "rc $LINENO $?"
    diropts -m0700; insinto /usr/share/d; doins -r t/sub; echo "rc $LINENO $?"
    echo x > x; setfattr -n user.k -v v x; echo "rc A $?"; insinto /usr/share/x; doins x; newbin x xb
}'''
def xattrs(root):
    who = "portage " if "merge-portage-" in root else "portuale"
    for p in ("/usr/share/x/x", "/usr/bin/xb"):
        print("  ", who, p, os.listxattr(root + p) if os.path.exists(root + p) else "(absent)")
for eapi in ("8", "5"):
    merge_case("doins EAPI " + eapi, [["=dev-libs/d-1", C], xattrs], {"dev-libs/d-1": {"EAPI": eapi, "BODY": body if eapi == "8" else body.replace("newins - std", "newins - std")}})
merge_case("doins FEATURES=xattr", [["=dev-libs/d-1", C], xattrs], {"dev-libs/d-1": {"BODY": body}},
           make_conf='FEATURES="${FEATURES} xattr"\n')
