import sys, time, re, gzip; from g21_remote_lib import *
E = {"dev-libs/a-1": A("1", IUSE="foo"), "dev-libs/a-2": A("2", IUSE="foo")}
P = ["-g", "-K", "-p", "-v", "--color=n", "dev-libs/a"]
def nap(root): time.sleep(1.1)
def copy_to(sub):
    def publish_sub(root): publish(root, sub)
    return publish_sub
def rw(sub, fn):
    def rewrite(root):
        for n in ("Packages",):
            p = d(root) + "/" + sub + "/" + n
            t = fn(open(p).read())
            open(p, "w").write(t)
            with gzip.open(p + ".gz", "wt") as f: f.write(t)
    return rewrite
which = sys.argv[1:] or ["prio", "localremote", "rebuilt", "use", "excl"]
if "prio" in which:
    # binhost "low" priority 1 has the newer build (with foo), "high" priority 10 the older one
    for label, lo, hi in (("older-in-high", 1, 10), ("older-in-low", 10, 1)):
        merge_case("prio " + label, [B(), copy_to("old"), nap, B(), copy_to("new"),
            binrepos(("older", "old", "verify-signature = false\npriority = %d" % hi), ("newer", "new", "verify-signature = false\npriority = %d" % lo)),
            ["-G", "-v", "--color=n", "dev-libs/a"], dl], E)
if "localremote" in which:
    # same CPV and BUILD_ID locally (older) and remotely (newer)
    merge_case("local-vs-remote-same-id", [B(), copy_to("old"), nap, B(), copy_to("binhost"),
        lambda root: shutil.copytree(d(root) + "/old", pk(root), dirs_exist_ok=True), binrepos(NS()), P,
        ["-g", "-K", "-v", "--color=n", "dev-libs/a"], dl], E)
if "rebuilt" in which:
    R = ["-g", "-K", "-u", "-p", "-v", "--color=n", "--rebuilt-binaries=y", "@world"]
    merge_case("rebuilt-remote", [B(), copy_to("old"), ["-K", "-q", "--color=n", "=dev-libs/a-1"] , nap, B(), copy_to("binhost"), binrepos(NS()), R, [*R[:-1], "dev-libs/a"]], E) if False else None
    merge_case("rebuilt-remote", [B(), binrepos(), ["-K", "-q", "--color=n", "dev-libs/a"], lambda root: shutil.rmtree(pk(root)) or os.makedirs(pk(root)), nap, B(), copy_to("binhost"), binrepos(NS()), R], E)
if "use" in which:
    merge_case("respect-use", [B(), copy_to("binhost"), binrepos(NS()), P, [*P[:-1], "--binpkg-respect-use=y", "dev-libs/a"], [*P[:-1], "--binpkg-respect-use=n", "dev-libs/a"]], E, config={"package.use": "dev-libs/a foo"})
if "excl" in which:
    merge_case("exclude-include", [B(), B("2"), copy_to("binhost"), binrepos(NS()), [*P[:-1], "--usepkg-exclude", "dev-libs/a", "dev-libs/a"],
        [*P[:-1], "--usepkg-include", "dev-libs/b", "dev-libs/a"], [*P[:-1], "--getbinpkg-exclude", "dev-libs/a", "dev-libs/a"],
        binrepos(("h", "binhost", "verify-signature = false\ngetbinpkg-exclude = a\n")), P,
        [*P[:-1], "--getbinpkg-include", "dev-libs/a", "dev-libs/a"]], E)
