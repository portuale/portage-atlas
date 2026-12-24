import sys, os; sys.path.insert(0, "scenarios"); from merge import *
def userx(root): os.setxattr(root + "/usr/share/f", "user.k", b"admin")
def val(root):
    print("   value", os.getxattr(root + "/usr/share/f", "user.k"), root.split("merge-")[1][:7])
eb = {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\nsrc_install() { dodir /usr/share; echo 1 > "${ED}/usr/share/f"; setfattr -n user.k -v one "${ED}/usr/share/f"; }'}}
for label, mk in (("default", ""), ("-xattr", 'FEATURES="${FEATURES} -xattr"\n'), ("xattr", 'FEATURES="${FEATURES} xattr"\n')):
    merge_case("hand-set xattr, identical reinstall, FEATURES " + label, [["=dev-libs/a-1", "--color=n"], userx, ["=dev-libs/a-1", "--color=n"], val], eb, make_conf=mk)
