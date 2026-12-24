import sys; from g22_lib import *

GOOD = b"G" * 5000
P = "dev-libs/a"
want = set(sys.argv[1:])


def setup(thin="true", extra=(), manifest_lines=None):
    def write_repo(root):
        r = side(root) + "/repo"
        with open(r + "/metadata/layout.conf", "w") as f:
            f.write(f"masters =\nthin-manifests = {thin}\n")
        d = r + "/" + P
        for n, t in extra:
            os.makedirs(os.path.dirname(d + "/" + n), exist_ok=True)
            with open(d + "/" + n, "w") as f:
                f.write(t)
        if manifest_lines is not None:
            with open(d + "/Manifest", "w") as f:
                f.write("".join(l + "\n" for l in manifest_lines))
    return write_repo


def show(root):
    d = side(root) + "/repo/" + P
    for n in sorted(os.listdir(d)):
        print("  pkgdir", n)
    p = d + "/Manifest"
    print("  Manifest:", [l[:45] + "..." + l[-6:] for l in open(p).read().splitlines()] if os.path.exists(p) else None)
    if os.path.exists(p):
        print("  Manifest sha", hashlib.sha1(open(p, "rb").read()).hexdigest()[:10], oct(os.stat(p).st_mode))


def eb(cmd="manifest", *opts):
    def f(root):
        pass
    return ["ebuild", f"@EB@", *opts, cmd]


def case(label, pre, cmds, ebuilds=None, server={"/a.bin": GOOD}, make_conf=""):
    if want and label not in want:
        return
    FILES.clear(); FILES.update(server); LOG.clear()
    steps = [pre]
    for c in cmds:
        steps += [c, show, reqs, ls] if not callable(c) else [c]
    merge_case(label, steps, ebuilds or {"dev-libs/a-1": simple(f"{URL}/a.bin")}, make_conf=make_conf)


# the ebuild path is per side: rewrite "@EB@" when the command runs.
_orig = merge.Side.run
merge.Side.run = lambda self, argv: _orig(self, [a.replace("@EB@", f"{self.repo}/{P}/a-1.ebuild") for a in argv])

AUX = (("files/x.patch", "patch\n"), ("files/sub/y", "y\n"), ("metadata.xml", "<pkgmetadata/>\n"), ("ChangeLog", "c\n"), ("files/.hidden", "h\n"))
case("thin_basic", setup(), [["ebuild", "@EB@", "manifest"]])
case("thick_basic", setup("false", AUX), [["ebuild", "@EB@", "manifest"]])
case("thick_digest", setup("false", AUX), [["ebuild", "@EB@", "digest"]])
case("thin_stale_dist", setup(manifest_lines=[dist_line("a.bin", b"old"), dist_line("gone.bin", b"gone")]), [["ebuild", "@EB@", "manifest"]])
case("thin_stale_distfile_present", lambda root: (setup(manifest_lines=[dist_line("a.bin", GOOD)])(root), put("a.bin", b"B" * 5000)(root)),
     [["ebuild", "@EB@", "manifest"], ["ebuild", "@EB@", "--force", "manifest"]])
case("thin_force_wrong_manifest", lambda root: (setup(manifest_lines=[dist_line("a.bin", b"old")])(root)),
     [["ebuild", "@EB@", "--force", "manifest"]])
case("thin_unfetchable", setup(), [["ebuild", "@EB@", "manifest"]], server={})
case("thin_restrict_fetch", setup(), [["ebuild", "@EB@", "manifest"]],
     ebuilds={"dev-libs/a-1": simple(f"{URL}/a.bin", extra='RESTRICT="fetch"')})
case("thin_no_src", setup(), [["ebuild", "@EB@", "manifest"]], ebuilds={"dev-libs/a-1": {}})
case("fetch_cmd", setup(manifest_lines=[dist_line("a.bin", GOOD)]), [["ebuild", "@EB@", "fetch"]])
case("assume_digests", setup(manifest_lines=[dist_line("a.bin", GOOD)]), [["ebuild", "@EB@", "manifest"]], server={})
