import sys, os, glob; sys.path.insert(0, "scenarios"); from merge import *
def inst(body, **kw):
    return dict({"BODY": 'S="${WORKDIR}"\nsrc_install() {\n' + body + '\n}'}, **kw)
def E(*a): return [*a, "--color=n"]
only = sys.argv[1:]
def case(name, label, steps, eb, **kw):
    if not only or name in only: merge_case(label, steps, eb, **kw)

def merged_usr(root):
    os.makedirs(root + "/usr/bin"); os.symlink("usr/bin", root + "/bin")
case("usrmove", "upgrade moves file from /bin to /usr/bin, /bin -> usr/bin", [merged_usr, E("=dev-libs/a-1"), E("=dev-libs/a-2")],
     {"dev-libs/a-1": inst('dodir /bin; echo 1 > "${ED}/bin/x"'), "dev-libs/a-2": inst('dodir /usr/bin; echo 2 > "${ED}/usr/bin/x"')},
     show=["/usr/bin/x"])
case("usrmove2", "two packages, same file through /bin and /usr/bin", [merged_usr, E("=dev-libs/a-1"), E("=dev-libs/b-1"), E("--unmerge", "dev-libs/a")],
     {"dev-libs/a-1": inst('dodir /bin; echo a > "${ED}/bin/x"'), "dev-libs/b-1": inst('dodir /usr/bin; echo b > "${ED}/usr/bin/x"')},
     show=["/usr/bin/x"])
case("blocker", "replacing a soft-blocked package", [E("=dev-libs/a-1"), E("=dev-libs/b-1")],
     {"dev-libs/a-1": inst('dodir /usr/share; echo a > "${ED}/usr/share/x"'),
      "dev-libs/b-1": inst('dodir /usr/share; echo b > "${ED}/usr/share/x"', RDEPEND="!dev-libs/a")}, show=["/usr/share/x"])

body = ('dodir /usr/share/doc/a /usr/share/man/man1 /usr/share/a /usr/lib/a; echo d > "${ED}/usr/share/doc/a/R"; echo m > "${ED}/usr/share/man/man1/a.1"; '
        'echo k > "${ED}/usr/share/a/keep.txt"; echo z > "${ED}/usr/share/a/drop.txt"; echo p > "${ED}/usr/lib/a/x.pyc"; ln -s drop.txt "${ED}/usr/share/a/l"')
def mask(name, value, extra=""):
    case(name, "INSTALL_MASK=" + value + " " + extra, [E("=dev-libs/a-1")], {"dev-libs/a-1": inst(body)},
         make_conf=f'INSTALL_MASK="{value}"\n' + extra)
mask("mask1", "/usr/share/a *.pyc")
mask("mask2", "/usr/share/a -/usr/share/a/keep.txt")
mask("mask3", "/usr/share/a/ *.1")
mask("mask4", "*.txt -keep.txt")
mask("mask5", "/usr/share/a/*", 'FEATURES="${FEATURES} nodoc noman"\n')
mask("mask6", "/usr/share/d?c/ /usr/*/man")

def stamp(root):
    st = os.lstat(root + "/usr/share/f"); l = os.lstat(root + "/usr/share/l")
    try: x = os.getxattr(root + "/usr/share/f", "user.k")
    except OSError as e: x = e.errno
    print("   mtime f", int(st.st_mtime), "l", int(l.st_mtime), "xattr", x, root.split("merge-")[1][:7])
xb = 'dodir /usr/share; echo 1 > "${ED}/usr/share/f"; setfattr -n user.k -v %s "${ED}/usr/share/f" || die; touch -d @1000000 "${ED}/usr/share/f"; dosym f /usr/share/l; touch -h -d @2000000 "${ED}/usr/share/l"'
case("xattr", "xattrs and mtimes: install, same content new xattr", [E("=dev-libs/a-1"), stamp, E("=dev-libs/a-2"), stamp],
     {"dev-libs/a-1": inst(xb % "one"), "dev-libs/a-2": inst(xb % "two")})
def userx(root): os.setxattr(root + "/usr/share/f", "user.k", b"admin")
case("userxattr", "reinstall identical file keeps a hand-set xattr", [E("=dev-libs/a-1"), userx, E("=dev-libs/a-1"), stamp],
     {"dev-libs/a-1": inst(xb % "one")})

# a failure in the middle of the copy: a symlink loop where the package needs a directory
def loop(root):
    os.makedirs(root + "/usr/share"); os.symlink("loop", root + "/usr/share/loop")
case("midfail", "merge fails part way (symlink loop)", [loop, E("=dev-libs/a-1")],
     {"dev-libs/a-1": inst('dodir /usr/share/loop /usr/share/a; echo 1 > "${ED}/usr/share/loop/f"; echo 2 > "${ED}/usr/share/a/g"')}, show=["/usr/share/a/g"])
