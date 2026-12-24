# quickpkg of an installed package with a protected config file and a missing file, both formats.
import sys; from g22_binlib import *

EB = {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\nsrc_install() { insinto /usr/share/a; echo hello > f; doins f; echo gone > g; doins g; '
                       'dosym f /usr/share/a/l; insinto /etc; echo cfg=1 > a.conf; doins a.conf; keepdir /var/lib/a; }'}}
for fmt in ("gpkg", "xpak"):
    for opts in ((), ("--include-config=y",), ("--include-unmodified-config=y",)):
        mc = f'BINPKG_FORMAT="{fmt}"\nCONFIG_PROTECT="/etc"\n'
        print("########", fmt, opts)
        made = {}
        for reader in ("portage", "portuale"):
            s = make(reader, mc, EB)
            emerge(s, "=dev-libs/a-1", show=False)
            open(s.root + "/etc/a.conf", "w").write("secret=local\n")
            os.remove(s.root + "/usr/share/a/g")
            cmd = ["quickpkg", *opts, "dev-libs/a"] if reader == "portage" else ["sestante", "quickpkg", *opts, "dev-libs/a"]
            rc, out = s.run(cmd)
            p = pkgs(s)
            print(f"  {reader}: rc {rc} pkgs={[os.path.basename(x) for x in p]}")
            print("\n".join("    " + l for l in out.splitlines() if l.strip())[-600:])
            if p:
                made[reader] = (s, p[0])
        for writer, (ws, pkg) in made.items():
            rc, out, rs = install("portage", pkg, mc, EB, show=False, index=ws.dir + "/pkgdir/Packages")
            t = {k: v for k, v in rs.snapshot().items() if k.startswith(("/usr/share/a", "/etc/a", "/etc/._", "/var/lib/a"))}
            print(f"  {writer}'s package, installed by portage: rc {rc}", t)
