import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
def damage(how):
    def f(root):
        d = os.path.join(os.path.dirname(root), "pkgdir")
        p = [os.path.join(b, n) for b, _, ns in os.walk(d) for n in ns if "g20bb" in n][0]
        if how == "flip":
            st = os.stat(p)
            b = bytearray(open(p, "rb").read()); b[len(b) // 2] ^= 0xff
            open(p, "wb").write(b); os.utime(p, (st.st_atime, st.st_mtime))
        elif how == "truncate":
            os.truncate(p, os.path.getsize(p) // 2)
        elif how == "delete":
            os.unlink(p)
    f.__name__ = how
    return f
for fmt in ("gpkg", "xpak"):
    for how in ("flip", "truncate", "delete"):
        merge_case(f"damaged {fmt} binpkg: {how}", [["--buildpkgonly", "dev-libs/g20bb", C], damage(how), ["--usepkgonly", "dev-libs/g20bb", C], pkgdir, vdb],
            {"dev-libs/g20bb-1": pkg()}, make_conf=f'BINPKG_FORMAT="{fmt}"\n')
