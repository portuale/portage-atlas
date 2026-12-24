# --getbinpkg from a 127.0.0.1 binhost: good, tampered, truncated and unavailable package.
import sys; from g22_binlib import *

EB = {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\nsrc_install() { insinto /usr/share/a; echo hello > f; doins f; }'}}
for fmt in ("gpkg", "xpak"):
    w = make("portage", f'BINPKG_FORMAT="{fmt}"\n', EB)
    emerge(w, "-B", "=dev-libs/a-1", show=False)
    base = w.dir + "/pkgdir/"
    good = open(pkgs(w)[0], "rb").read()
    index = open(base + "Packages", "rb").read()
    rel = "/" + os.path.relpath(pkgs(w)[0], base)
    for label, body in (("good", good), ("tampered", good[:100] + bytes([good[100] ^ 1]) + good[101:]), ("short", good[:1000]), ("missing", None)):
        for args in (("-gK",), ("-gk",)):
            if args == ("-gk",) and label != "missing":
                continue
            print("########", fmt, label, args)
            for reader in ("portage", "portuale"):
                FILES.clear(); LOG.clear()
                FILES["/Packages"] = index
                if body is not None:
                    FILES[rel] = body
                s = make(reader, f'BINPKG_FORMAT="{fmt}"\nPORTAGE_BINHOST="{URL}"\nFEATURES="${{FEATURES}} -binpkg-request-signature"\n', EB)
                rc, out = emerge(s, *args, "=dev-libs/a-1", show=False)
                left = sorted(f for _, _, fs in os.walk(s.dir + "/pkgdir") for f in fs if not f.startswith("Packages"))
                lines = [l for l in out.splitlines() if re.search(r"emerge:|!!!|Reason|\[(ebuild|binary)", l)]
                print(f"  {reader}: rc {rc} merged={'/usr/share/a/f' in tree(s)} left={left}")
                print("    " + " / ".join(lines[:5])[:300])
                print("    requests", LOG)
