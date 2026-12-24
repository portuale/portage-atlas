import sys; from g22_binlib import *

for fmt, comp in (("gpkg", None), ("xpak", None), ("gpkg", "bzip2"), ("gpkg", "xz"), ("gpkg", "gzip"), ("gpkg", ""),
                  ("xpak", "xz"), ("xpak", ""), ("gpkg", "lz4"), ("gpkg", "bogus")):
    if sys.argv[1:] and f"{fmt}:{comp}" not in sys.argv[1:]:
        continue
    mc = f'BINPKG_FORMAT="{fmt}"\n' + ("" if comp is None else f'BINPKG_COMPRESS="{comp}"\n')
    print("########", fmt, comp)
    built = {}
    for who in ("portage", "portuale"):
        s = make(who, mc)
        rc, out = emerge(s, "-B", "=dev-libs/a-1", tail=700, show=comp in ("bogus", "lz4"))
        p = pkgs(s)
        print(f"  {who} built rc={rc}", [x[len(s.dir):] for x in p])
        for x in p:
            if comp == "bogus":
                print("    size", os.path.getsize(x))
            elif x.endswith(".gpkg.tar"):
                print("    members", [m[0] for m in members(x)])
            else:
                print("    magic", open(x, "rb").read(6))
        if p:
            built[who] = (s, p[0])
    for writer, (ws, pkg) in built.items():
        trees = {}
        for reader in ("portage", "portuale"):
            rc, out, rs = install(reader, pkg, mc, show=False, index=ws.dir + "/pkgdir/Packages")
            trees[reader] = tree(rs)
            print(f"  {writer} -> {reader}: rc {rc}")
            if rc:
                print(out[-900:])
        a, b = trees["portage"], trees["portuale"]
        d = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
        print("    tree differs:", [(k[:40], a.get(k, "-")[:40], b.get(k, "-")[:40]) for k in d])
        if fmt == "gpkg" and comp is None and writer == "portage":
            print("    tree:", {k[:50]: v[:30] for k, v in a.items()})
