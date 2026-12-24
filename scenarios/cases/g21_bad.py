import sys, io, tarfile; from g21_lib import *
E = {"dev-libs/a-1": A("1"), "dev-libs/z-1": {}}
def junk(names_data):
    def add_junk(root):
        os.makedirs(pk(root) + "/dev-libs/b", exist_ok=True)
        for n, data in names_data: open(pk(root) + "/" + n, "wb").write(data)
    return add_junk
def noindex(root):
    pass
def t(members):
    b = io.BytesIO()
    with tarfile.open(fileobj=b, mode="w") as tf:
        for n in members:
            i = tarfile.TarInfo(n); i.size = 3; tf.addfile(i, io.BytesIO(b"abc"))
    return b.getvalue()
B = ["-B", "=dev-libs/a-1", "--color=n", "-q"]
P = ["-k", "-p", "--color=n", "dev-libs/a"]
cases = {"empty": b"", "text": b"hello world\n" * 100, "truncated-tar": None, "tar-no-metadata": t(["x/y"]), "dir-like-gpkg": t(["b-1-1/gpkg-1"])}
for name, data in cases.items():
    if data is None: data = t(["b-1-1/gpkg-1", "b-1-1/metadata.tar.zst"])[:700]
    for ext in ("b/b-1-1.gpkg.tar",) if name != "text" else ("b/b-1-1.gpkg.tar", "b-1.tbz2", "b/b-1-1.xpak"):
        merge_case("junk %s %s" % (name, ext), [B, junk([("dev-libs/" + ext, data)]), P], E)
