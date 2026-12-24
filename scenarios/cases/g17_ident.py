import sys, os; sys.path.insert(0, "scenarios"); from merge import *
def inst(body): return {"BODY": 'S="${WORKDIR}"\nsrc_install() {\n' + body + '\n}'}
def E(*a): return [*a, "--color=n"]
seen = {}
def ino(root):
    who = root.split("merge-")[1][:7]; st = os.lstat(root + "/usr/share/f")
    print("  ", who, "inode kept" if seen.get(who) == st.st_ino else "inode new/first", "xattrs", os.listxattr(root + "/usr/share/f"))
    seen[who] = st.st_ino
plain = 'dodir /usr/share; echo 1 > "${ED}/usr/share/f"'
for label, body, mk in (("no xattr in image", plain, ""), ("xattr in image", plain + '; setfattr -n user.k -v one "${ED}/usr/share/f"', ""),
                        ("control FEATURES=-xattr", plain + '; setfattr -n user.k -v one "${ED}/usr/share/f"', 'FEATURES="${FEATURES} -xattr"\n')):
    seen.clear()
    merge_case("identical reinstall: " + label, [E("=dev-libs/a-1"), ino, E("=dev-libs/a-1"), ino], {"dev-libs/a-1": inst(body)}, make_conf=mk)

def userx(root): os.setxattr(root + "/usr/share/f", "user.k", b"admin")
def val(root):
    print("   value", os.getxattr(root + "/usr/share/f", "user.k"), root.split("merge-")[1][:7])
seen.clear()
merge_case("identical reinstall after hand-set xattr", [E("=dev-libs/a-1"), userx, ino, E("=dev-libs/a-1"), ino, val],
           {"dev-libs/a-1": inst(plain + '; setfattr -n user.k -v one "${ED}/usr/share/f"')})
