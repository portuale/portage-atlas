import sys; from g22_lib import *

GOOD = b"G" * 5000
FILES["/a.bin"] = GOOD
P = "dev-libs/a"
A = ["=dev-libs/a-1", "--color=n", "--quiet-build=y"]
want = set(sys.argv[1:])
E = {"dev-libs/a-1": simple(f"{URL}/a.bin")}


def thick(root):
    """Turn the repo thick and write a full Manifest (EBUILD, AUX, MISC, DIST)."""
    r = side(root) + "/repo"
    with open(r + "/metadata/layout.conf", "w") as f:
        f.write("masters =\nthin-manifests = false\n")
    d = r + "/" + P
    os.makedirs(d + "/files", exist_ok=True)
    for n, t in (("files/x.patch", "patch\n"), ("metadata.xml", "<pkgmetadata/>\n")):
        with open(d + "/" + n, "w") as f:
            f.write(t)
    lines = []
    for tag, n, p in (("AUX", "x.patch", "files/x.patch"), ("EBUILD", "a-1.ebuild", "a-1.ebuild"), ("MISC", "metadata.xml", "metadata.xml")):
        lines.append(tag + dist_line(n, open(d + "/" + p, "rb").read())[4:])
    with open(d + "/Manifest", "w") as f:
        f.write("\n".join(lines + [dist_line("a.bin", GOOD)]) + "\n")


def edit(rel, how="append"):
    def tamper(root):
        p = side(root) + "/repo/" + P + "/" + rel
        if how == "append":
            open(p, "a").write("# tampered\n")
        elif how == "new":
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w").write("x\n")
        elif how == "rm":
            os.remove(p)
    return tamper


for feat in ("strict", "-strict"):
    mc = f'FEATURES="${{FEATURES}} {feat}"\n'
    for label, step in (("clean", None), ("ebuild", edit("a-1.ebuild")), ("aux", edit("files/x.patch")),
                        ("misc", edit("metadata.xml")), ("foreign_patch", edit("files/y.patch", "new")),
                        ("foreign_ebuild", edit("a-2.ebuild", "new")), ("aux_missing", edit("files/x.patch", "rm"))):
        name = f"{feat}_{label}"
        if want and name not in want:
            continue
        merge_case(name, [thick, *([step] if step else []), A], E, make_conf=mc)
