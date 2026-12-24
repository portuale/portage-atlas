# -k/--pretend with an invalid gpkg beside a good ebuild; index present; signature required; xpak damage.
import sys; want2 = sys.argv[1:]; sys.argv[1:] = ["none"]
exec(open("scenarios/cases/g22_tamper.py").read())


def both(label, path, args=("-K",), mc=MC, index=None, base=None):
    if want2 and label not in want2:
        return
    print("########", label)
    for reader in ("portage", "portuale"):
        rc, out, s = install(reader, path, mc, EB, show=False, args=args, index=index)
        files = {k: v[:20] for k, v in tree(s).items() if not v.startswith("dir")}
        left = [f for _, _, fs in os.walk(s.dir + "/pkgdir") for f in fs if not f.startswith("Packages")]
        msg = [l for l in out.splitlines() if re.search(r"!!!|rror|anger|nvalid|no binary|Traceback|corrupt|ailed|ebuild .*R|binary|emerge:|Reason|Got|Expect", l)]
        print(f"  {reader}: rc {rc} merged={files} pkgdir={left}")
        print("    " + "\n    ".join(m[:200] for m in msg[:9]))


v = dict(variants())
for n in ("truncated_half", "no_manifest"):
    both("usepkg_" + n, v[n], args=("-k",))
    both("usepkg_pretend_" + n, v[n], args=("-kpv",))
INDEX = w.dir + "/pkgdir/Packages"
for n in ("truncated_half", "image_byte_flipped"):
    both("index_" + n, v[n], mc='BINPKG_FORMAT="gpkg"\n', index=INDEX)
    both("index_usepkg_" + n, v[n], mc='BINPKG_FORMAT="gpkg"\n', args=("-k",), index=INDEX)
both("request_signature_unsigned", v["control"], mc=MC.replace("-pkgdir", "binpkg-request-signature -pkgdir"))

x = make("portage", 'BINPKG_FORMAT="xpak"\nBINPKG_COMPRESS="bzip2"\n', EB)
emerge(x, "-B", "=dev-libs/a-1", show=False)
XP = pkgs(x)[0]
raw = open(XP, "rb").read()
start = raw.index(b"XPAKPACK")
os.makedirs(OUT, exist_ok=True)


def xraw(name, data):
    os.makedirs(f"{OUT}/x{name}", exist_ok=True)
    p = f"{OUT}/x{name}/a-1-1.xpak"
    open(p, "wb").write(data)
    return p


XMC = 'BINPKG_FORMAT="xpak"\nFEATURES="${FEATURES} -pkgdir-index-trusted"\n'
both("xpak_control", XP, mc=XMC)
both("xpak_no_trailer", xraw("notrailer", raw[:start]), mc=XMC)
both("xpak_truncated_image", xraw("truncimg", raw[: start // 2] + raw[start:]), mc=XMC)
both("xpak_image_bitflip", xraw("flip", raw[: start // 2] + bytes([raw[start // 2] ^ 0xFF]) + raw[start // 2 + 1:]), mc=XMC)


def ximage(name, extra):
    import bz2
    src = tarfile.open(fileobj=io.BytesIO(bz2.decompress(raw[:start])))
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.GNU_FORMAT) as dst:
        for m in src.getmembers():
            dst.addfile(m, src.extractfile(m) if m.isfile() else None)
        for kw, d in extra:
            m = tarfile.TarInfo(kw.pop("name"))
            for k, val in kw.items():
                setattr(m, k, val)
            m.size = len(d)
            dst.addfile(m, io.BytesIO(d) if d else None)
    return xraw(name, bz2.compress(buf.getvalue()) + raw[start:])


both("xpak_traversal", ximage("trav", [({"name": "./../escaped"}, b"x")]), mc=XMC)
both("xpak_symlink_out", ximage("sym", [({"name": "./usr/share/a/out", "type": tarfile.SYMTYPE, "linkname": "/var/tmp"}, b""),
                                        ({"name": "./usr/share/a/out/g22-escaped"}, b"x")]), mc=XMC)
