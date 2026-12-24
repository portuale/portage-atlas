import sys, os, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
body = '''S="${WORKDIR}"
src_install() { insinto /usr/share/${PN}; echo ${PF} > f; doins f; }
pkg_prerm() { echo "prerm ${PF}" >> "${EROOT}/log"; }
pkg_postrm() { echo "postrm ${PF}" >> "${EROOT}/log"; }'''
V = "/var/db/pkg/dev-libs/g20ka-1/"
E = {"dev-libs/g20ka-1": pkg(body=body), "dev-libs/g20ka-2": pkg(body=body), "dev-libs/g20kb-1": pkg("dev-libs/g20ka", body=body)}
def named(name, fn):
    fn.__name__ = name
    return fn
def rm(*n):
    def f(root):
        for x in n:
            if os.path.exists(root + V + x): os.unlink(root + V + x)
    return named("rm " + " ".join(n), f)
def put(name, data):
    def f(root):
        open(root + V + name, "wb").write(data)
    return named("put " + name, f)
def mkdir(d):
    return named("mkdir " + d, lambda root: os.makedirs(root + "/var/db/pkg/" + d))
def merging(root):
    shutil.copytree(root + V, root + "/var/db/pkg/dev-libs/-MERGING-g20ka-1")
damage = {
    "no SLOT": rm("SLOT", "metadata"), "no EAPI": rm("EAPI", "metadata"), "no CONTENTS": rm("CONTENTS"),
    "garbage CONTENTS line": put("CONTENTS", b"nonsense here\nobj /usr/share/g20ka/f 0 0\n\x00\xff\n"),
    "no environment": rm("environment.bz2"), "corrupt environment": put("environment.bz2", b""),
    "no ebuild": rm("g20ka-1.ebuild"), "no repository": rm("repository", "metadata"), "bad COUNTER": put("COUNTER", b"abc\n"),
    "no PF CATEGORY": rm("PF", "CATEGORY"), "empty entry": mkdir("dev-libs/g20kz-1"), "invalid dir name": mkdir("dev-libs/junk"),
    "-MERGING- leftover": merging,
    "ascii garbage line": put("CONTENTS", b"nonsense here\ndir /usr\ndir /usr/share\ndir /usr/share/g20ka\n"),
    "one latin-1 byte": put("CONTENTS", b"dir /usr\ndir /usr/share\ndir /usr/share/g20ka\ndir /usr/share/caf\xe9\n"),
}
ONLY = sys.argv[1:]
for label, d in damage.items():
    if ONLY and label not in ONLY: continue
    merge_case("corrupt: " + label, [["=dev-libs/g20ka-1", C], ["dev-libs/g20kb", C], d,
        ["-puDN", "@world", C], ["--depclean", "-p", C], ["--unmerge", "dev-libs/g20ka", C], vdb, cat("/log")], E)
