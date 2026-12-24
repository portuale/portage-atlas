import sys, os, stat; sys.path.insert(0, "scenarios"); from merge import *

def inst(body, **kw):
    return dict({"BODY": 'S="${WORKDIR}"\nsrc_install() {\n' + body + '\n}'}, **kw)
def E(a): return [a, "--color=n"]
only = sys.argv[1:]
def want(n): return not only or n in only
def case(name, label, steps, eb, **kw):
    if want(name): merge_case(label, steps, eb, **kw)

def two(name, label, b1, b2, show, pre=None, **kw):
    steps = ([pre] if pre else []) + [E("=dev-libs/a-1"), E("=dev-libs/a-2")]
    case(name, label, steps, {"dev-libs/a-1": inst(b1), "dev-libs/a-2": inst(b2)}, show=show, **kw)

def one(name, label, pre, body, show, **kw):
    case(name, label, [pre, E("=dev-libs/a-1")], {"dev-libs/a-1": inst(body)}, show=show, **kw)

two("file2dir", "upgrade: file becomes directory", 'dodir /usr/share; echo 1 > "${ED}/usr/share/x"',
    'dodir /usr/share/x; echo 2 > "${ED}/usr/share/x/y"', ["/usr/share/x", "/usr/share/x/y", "/usr/share/x.backup.0000"])
two("dir2file", "upgrade: directory becomes file", 'dodir /usr/share/x; echo 1 > "${ED}/usr/share/x/y"',
    'dodir /usr/share; echo 2 > "${ED}/usr/share/x"', ["/usr/share/x", "/usr/share/x.backup.0000"])
two("dir2link", "upgrade: directory becomes symlink", 'dodir /usr/share/x; echo 1 > "${ED}/usr/share/x/y"',
    'dodir /usr/share/z; echo 2 > "${ED}/usr/share/z/y"; dosym z /usr/share/x', ["/usr/share/x", "/usr/share/x.backup.0000", "/usr/share/z/y"])
two("link2dir", "upgrade: symlink becomes directory", 'dodir /usr/share/z; echo 1 > "${ED}/usr/share/z/y"; dosym z /usr/share/x',
    'dodir /usr/share/x; echo 2 > "${ED}/usr/share/x/y"', ["/usr/share/x", "/usr/share/x/y", "/usr/share/z/y"])
two("link2file", "upgrade: symlink becomes file", 'dodir /usr/share; echo 1 > "${ED}/usr/share/z"; dosym z /usr/share/x',
    'dodir /usr/share; echo 1 > "${ED}/usr/share/z"; echo 2 > "${ED}/usr/share/x"', ["/usr/share/x", "/usr/share/z"])

def dirfile(root):
    os.makedirs(root + "/usr/share/x"); open(root + "/usr/share/x/keep", "w").write("k\n")
one("dirblocksfile", "unowned directory where package installs a file", dirfile,
    'dodir /usr/share; echo 1 > "${ED}/usr/share/x"', ["/usr/share/x", "/usr/share/x.backup.0000"])

def dirfile_etc(root):
    os.makedirs(root + "/etc/x")
one("etcdirblocksfile", "protected path: directory where package installs a file", dirfile_etc,
    'dodir /etc; echo 1 > "${ED}/etc/x"', ["/etc/x", "/etc/._cfg0000_x", "/etc/x.backup.0000"])
one("etcfileblocksdir", "protected path: file where package installs a directory", lambda r: (os.makedirs(r+"/etc"), open(r+"/etc/x","w").write("u\n")),
    'dodir /etc/x; echo 1 > "${ED}/etc/x/y"', ["/etc/x", "/etc/x/y", "/etc/x.backup.0000"])

def fifo(root):
    os.makedirs(root + "/usr/share"); os.mkfifo(root + "/usr/share/x")
one("fifodest", "fifo where package installs a file", fifo, 'dodir /usr/share; echo 1 > "${ED}/usr/share/x"', ["/usr/share/x"],
    make_conf='FEATURES="${FEATURES} -protect-owned"\n')

two("samefile_mode", "upgrade keeps identical file, directory mode changes", 'dodir /usr/share/d; fperms 700 /usr/share/d; echo 1 > "${ED}/usr/share/d/f"',
    'dodir /usr/share/d; fperms 755 /usr/share/d; echo 1 > "${ED}/usr/share/d/f"', ["/usr/share/d", "/usr/share/d/f"])

def modes_body():
    return ('dodir /usr/bin /var/s; echo 1 > "${ED}/usr/bin/s"; fperms 4755 /usr/bin/s; echo 2 > "${ED}/usr/bin/g"; fperms 2711 /usr/bin/g; '
            'fperms 1777 /var/s; echo h > "${ED}/usr/bin/h1"; ln "${ED}/usr/bin/h1" "${ED}/usr/bin/h2"; mkfifo "${ED}/var/s/p" || die; '
            'dosym /nonexistent /usr/bin/dangling')
def links(root):
    a, b = os.stat(root + "/usr/bin/h1"), os.stat(root + "/usr/bin/h2")
    print("   hardlinked:", a.st_ino == b.st_ino, "mtime h1", int(a.st_mtime) > 0, root.split("merge-")[1][:8])
case("modes", "modes, hardlinks, fifo, dangling link", [E("=dev-libs/a-1"), links], {"dev-libs/a-1": inst(modes_body())},
     show=["/usr/bin/s", "/usr/bin/g", "/var/s", "/var/s/p", "/usr/bin/dangling"])

# image symlink pointing into ${D}
case("dlink7", "absolute symlink into D (EAPI 7)", [E("=dev-libs/a-1")],
     {"dev-libs/a-1": inst('dodir /usr/share; echo 1 > "${ED}/usr/share/t"; ln -s "${ED}/usr/share/t" "${ED}/usr/share/l"', EAPI="7")}, show=["/usr/share/l"])

case("newline", "file name with newline", [E("=dev-libs/a-1")],
     {"dev-libs/a-1": inst('dodir /usr/share; echo 1 > "${ED}/usr/share/a"$\'\\n\'b')})
case("slot", "new slot does not replace old one", [E("=dev-libs/a-1"), E("=dev-libs/a-2")],
     {"dev-libs/a-1": inst('dodir /usr/share; echo 1 > "${ED}/usr/share/one"', SLOT="1"),
      "dev-libs/a-2": inst('dodir /usr/share; echo 2 > "${ED}/usr/share/two"', SLOT="2")}, show=["/usr/share/one"])
def usermod(root): open(root + "/usr/share/x/f", "a").write("user\n")
case("modified", "reinstall / upgrade over a user-modified unprotected file", [E("=dev-libs/a-1"), usermod, E("=dev-libs/a-1")],
     {"dev-libs/a-1": inst('dodir /usr/share/x; echo 1 > "${ED}/usr/share/x/f"')}, show=["/usr/share/x/f"])
