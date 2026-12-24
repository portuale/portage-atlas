import sys; from g21_lib import *
E = {"dev-libs/a-1": A("1"), "dev-libs/c-1": {"RDEPEND": "dev-libs/a"}, "dev-libs/z-1": {}, "dev-libs/s-1": A("1")}
def moves(*lines):
    def add_updates(root):
        os.makedirs(d(root) + "/repo/profiles/updates", exist_ok=True)
        open(d(root) + "/repo/profiles/updates/1Q-2026", "w").write("".join(l + "\n" for l in lines))
    return add_updates
def meta(root):
    import tarfile, io
    files(root); index(root)
    print("      RDEPEND", [l for l in open(pk(root) + "/Packages").read().splitlines() if l.startswith(("RDEPEND", "CPV", "PATH", "SLOT"))])
B = ["-B", "--nodeps", "--color=n", "-q", "dev-libs/a", "dev-libs/c", "dev-libs/s"]
for label, ml in (("multi", ""), ("single", 'FEATURES="${FEATURES} -binpkg-multi-instance"\n')):
    merge_case("move " + label, [B, moves("move dev-libs/a dev-libs/b", "slotmove dev-libs/s 0 2"), ["--nodeps", "--color=n", "-q", "dev-libs/z"], meta,
        ["-K", "-p", "--color=n", "dev-libs/c"], ["-K", "-p", "--color=n", "dev-libs/s:2"]], E, make_conf=ml)
