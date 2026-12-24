# The same empty xpak with default FEATURES (pkgdir-index-trusted), no index and a good index.
import sys; from g22_binlib import *

EB = {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\nsrc_install() { insinto /usr/share/a; echo hello > f; doins f; }'}}
mc = 'BINPKG_FORMAT="xpak"\n'
w = make("portage", mc, EB)
emerge(w, "-B", "=dev-libs/a-1", show=False)
for args in (("-K",), ("-k",)):
    for reader in ("portage", "portuale"):
        s = make(reader, mc, EB)
        os.makedirs(s.dir + "/pkgdir/dev-libs/zz", exist_ok=True)
        os.makedirs(s.dir + "/pkgdir/dev-libs/a", exist_ok=True)
        shutil.copy(pkgs(w)[0], s.dir + "/pkgdir/dev-libs/a/")
        shutil.copy(w.dir + "/pkgdir/Packages", s.dir + "/pkgdir/")
        open(s.dir + "/pkgdir/dev-libs/zz/zz-1-1.xpak", "wb").close()
        rc, out = emerge(s, *args, "=dev-libs/a-1", show=False)
        print(args, reader, rc, "merged", "/usr/share/a/f" in tree(s), [l for l in out.splitlines() if "emerge:" in l or "nvalid" in l][:2])
