# One damaged, unrelated file in PKGDIR: does the rest of PKGDIR stay usable?
import sys; from g22_binlib import *

EB = {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\nsrc_install() { insinto /usr/share/a; echo hello > f; doins f; }'}}
for fmt in ("gpkg", "xpak"):
    mc = f'BINPKG_FORMAT="{fmt}"\nFEATURES="${{FEATURES}} -pkgdir-index-trusted"\n'
    w = make("portage", mc, EB)
    emerge(w, "-B", "=dev-libs/a-1", show=False)
    good = pkgs(w)[0]
    ext = "gpkg.tar" if fmt == "gpkg" else "xpak"
    for label, junk in (("control", None), ("empty", b""), ("garbage", b"junk" * 500),
                        ("truncated", open(good, "rb").read()[:3000])):
        for args in (("-k",), ("-K",), ("-kpv",), ("-pv",)):
            if args == ("-pv",) and label != "garbage":
                continue
            print("########", fmt, label, args)
            for reader in ("portage", "portuale"):
                s = make(reader, mc, EB)
                os.makedirs(s.dir + "/pkgdir/dev-libs/a", exist_ok=True)
                os.makedirs(s.dir + "/pkgdir/dev-libs/zz", exist_ok=True)
                shutil.copy(good, s.dir + "/pkgdir/dev-libs/a/")
                if junk is not None:
                    open(f"{s.dir}/pkgdir/dev-libs/zz/zz-1-1.{ext}", "wb").write(junk)
                rc, out = emerge(s, *args, "=dev-libs/a-1", show=False)
                lines = [l for l in out.splitlines() if re.search(r"emerge:|\[(ebuild|binary)|Invalid|Emerging", l)]
                print(f"  {reader}: rc {rc} merged={'/usr/share/a/f' in tree(s)} " + " / ".join(lines[:3])[:260])
