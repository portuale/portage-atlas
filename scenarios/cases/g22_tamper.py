import sys; from g22_binlib import *

MC = 'BINPKG_FORMAT="gpkg"\nBINPKG_COMPRESS=""\nFEATURES="${FEATURES} -pkgdir-index-trusted"\n'
EB = {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\nsrc_install() { insinto /usr/share/a; echo hello > f; doins f; }'}}
want = set(sys.argv[1:])
w = make("portage", MC, EB)
emerge(w, "-B", "=dev-libs/a-1", show=False)
GOOD = pkgs(w)[0]
OUT = w.dir + "/variants"


def read(path):
    with tarfile.open(path) as t:
        return [(m, t.extractfile(m).read() if m.isfile() else b"") for m in t.getmembers()]


def manifest_of(entries):
    out = ""
    for m, data in entries:
        n = m.name.split("/", 1)[1]
        if n != "Manifest":
            out += (f"DATA {n} {len(data)} BLAKE2B {hashlib.blake2b(data).hexdigest()} "
                    f"SHA512 {hashlib.sha512(data).hexdigest()}\n")
    return out.encode()


def write(name, entries):
    d = f"{OUT}/{name}"
    os.makedirs(d, exist_ok=True)
    p = f"{d}/a-1-1.gpkg.tar"
    with tarfile.open(p, "w", format=tarfile.GNU_FORMAT) as t:
        for m, data in entries:
            m.size = len(data)
            t.addfile(m, io.BytesIO(data) if m.isfile() else None)
    return p


def redo(entries, fix=True):
    if not fix:
        return entries
    return [(m, manifest_of(entries) if m.name.endswith("/Manifest") else d) for m, d in entries]


def inner(extra, prefix="image", base=None):
    """The image tar with extra members appended: (TarInfo kwargs, bytes)."""
    data = next(d for m, d in read(GOOD) if "/image.tar" in m.name)
    buf = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(data)) as src, tarfile.open(fileobj=buf, mode="w", format=tarfile.GNU_FORMAT) as dst:
        for m in src.getmembers():
            dst.addfile(m, src.extractfile(m) if m.isfile() else None)
        for kw, d in extra:
            m = tarfile.TarInfo(kw.pop("name"))
            for k, v in kw.items():
                setattr(m, k, v)
            m.size = len(d)
            dst.addfile(m, io.BytesIO(d) if d else None)
    return buf.getvalue()


def with_image(img, fix=True):
    return redo([(m, img if "/image.tar" in m.name else d) for m, d in read(GOOD)], fix)


def member(name):
    return [(m, d) for m, d in read(GOOD) if m.name.split("/")[1].startswith(name)]


def variants():
    raw = open(GOOD, "rb").read()
    good = read(GOOD)
    img = next(d for m, d in good if "/image.tar" in m.name)
    at = img.index(b"hello\n")
    yield "control", write("control", read(GOOD))
    yield "image_byte_flipped", write("flip", with_image(img[:at] + b"HELLO\n" + img[at + 6:], fix=False))
    yield "no_manifest", write("noman", [(m, d) for m, d in read(GOOD) if not m.name.endswith("Manifest")])
    yield "no_gpkg1", write("nogpkg1", redo([(m, d) for m, d in read(GOOD) if not m.name.endswith("gpkg-1")]))
    extra = tarfile.TarInfo("a-1-1/extra")
    yield "unlisted_member", write("unlisted", read(GOOD) + [(extra, b"x")])
    yield "listed_extra_member", write("listed", redo(read(GOOD)[:-1] + [(tarfile.TarInfo("a-1-1/extra"), b"x")] + read(GOOD)[-1:]))
    yield "manifest_empty", write("empty_man", [(m, b"" if m.name.endswith("Manifest") else d) for m, d in read(GOOD)])
    yield "truncated_half", _raw("trunc", raw[: len(raw) // 2])
    yield "truncated_tail", _raw("trunc2", raw[: raw.rindex(b"DATA image") + 30])
    yield "garbage", _raw("garb", b"not a package" * 100)
    yield "member_traversal", write("trav", with_image(inner([({"name": "image/../../escaped"}, b"x")])))
    yield "member_absolute", write("abs", with_image(inner([({"name": "/tmp/portuale-g22-abs"}, b"x")])))
    yield "member_outside_image", write("outside", with_image(inner([({"name": "stray/file"}, b"x")])))
    yield "symlink_escape", write("symesc", with_image(inner([
        ({"name": "image/usr/share/a/out", "type": tarfile.SYMTYPE, "linkname": "../../../../../.."}, b""),
        ({"name": "image/usr/share/a/out/g22"}, b"x")])))
    yield "device", write("dev", with_image(inner([({"name": "image/usr/share/a/dev", "type": tarfile.CHRTYPE}, b"")])))
    yield "fifo", write("fifo", with_image(inner([({"name": "image/usr/share/a/fifo", "type": tarfile.FIFOTYPE}, b"")])))
    yield "dup_member", write("dup", with_image(inner([({"name": "image/usr/share/a/f"}, b"second\n")])))


def _raw(name, data):
    os.makedirs(f"{OUT}/{name}", exist_ok=True)
    p = f"{OUT}/{name}/a-1-1.gpkg.tar"
    open(p, "wb").write(data)
    return p


for name, path in variants():
    if want and name not in want:
        continue
    print("########", name)
    for reader in ("portage", "portuale"):
        rc, out, s = install(reader, path, MC, EB, show=False)
        files = {k: v[:20] for k, v in tree(s).items() if not v.startswith("dir")}
        inpk = [f for _, _, fs in os.walk(s.dir + "/pkgdir") for f in fs if f != "Packages"]
        msg = [l for l in out.splitlines() if re.search(r"!!!|rror|anger|nvalid|no binary|Traceback|corrupt|ailed", l)]
        print(f"  {reader}: rc {rc} merged={files} pkgdir={inpk}")
        print("    " + " / ".join(msg)[:330])
