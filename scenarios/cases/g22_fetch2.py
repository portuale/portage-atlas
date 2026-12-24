import sys; from g22_lib import *

GOOD = b"G" * 5000
BAD = b"B" * 5000
BIG = bytes(range(256)) * 2000
P = "dev-libs/a"
A = ["=dev-libs/a-1", "--color=n", "--quiet-build=y"]
want = set(sys.argv[1:])


def E(src, **k):
    return {"dev-libs/a-1": simple(src, **k)}


def mirrors_file(text):
    def write_thirdparty(root):
        with open(side(root) + "/repo/profiles/thirdpartymirrors", "w") as f:
            f.write(text)
    return write_thirdparty


def ro(root):
    os.chmod(side(root) + "/distdir", 0o555)


def rw(root):
    os.chmod(side(root) + "/distdir", 0o755)


def case(label, server, pre, ebuilds=None, make_conf="", man=None, steps=None, **kw):
    if want and label not in want:
        return
    FILES.clear(); CUT.clear(); LOG.clear(); NORANGE.clear()
    FILES.update(server)
    man = man if man is not None else [dist_line("a.bin", GOOD)]
    merge_case(label, [manifest(P, *man), *pre, *(steps or [A, reqs, ls])], ebuilds or E(f"{URL}/a.bin"),
               make_conf=make_conf, **kw)


def cut(root):
    CUT["/a.bin"] = 400000; NORANGE.add("/a.bin")


def heal(root):
    CUT.clear(); NORANGE.clear()


case("resume_across_runs", {"/a.bin": BIG}, [cut], man=[dist_line("a.bin", BIG)], steps=[A, reqs, ls, heal, A, reqs, ls])
# mirrors and order
M = f'GENTOO_MIRRORS="{URL}/g1 {URL}/g2"\n'
case("order_default", {}, [], E(f"{URL}/s1/a.bin {URL}/s2/a.bin"), make_conf=M)
case("order_primaryuri", {}, [], E(f"{URL}/s1/a.bin {URL}/s2/a.bin", extra='RESTRICT="primaryuri"'), make_conf=M)
case("order_restrict_mirror", {}, [], E(f"{URL}/s1/a.bin", extra='RESTRICT="mirror"'), make_conf=M)
case("force_mirror", {}, [], E(f"{URL}/s1/a.bin"), make_conf=M + 'FEATURES="${FEATURES} force-mirror"\n')
case("thirdparty", {}, [mirrors_file(f"foo {URL}/t1 {URL}/t2 {URL}/t3\n")], E("mirror://foo/x/a.bin"), make_conf=M)
case("mirror_unknown", {}, [], E("mirror://nope/x/a.bin"), make_conf=M)
case("mirror_gentoo", {}, [mirrors_file(f"gentoo {URL}/tg\n")], E("mirror://gentoo/x/a.bin"), make_conf=M)
case("custommirror", {}, [], E(f"{URL}/s1/a.bin"), make_conf=M, config={"mirrors": f"local {URL}/loc"})
case("checksum_try", {"/s1/a.bin": GOOD, **{f"/g{i}/distfiles/a.bin": BAD for i in range(1, 8)}}, [], E(f"{URL}/s1/a.bin"),
     make_conf='GENTOO_MIRRORS="' + " ".join(f"{URL}/g{i}" for i in range(1, 8)) + '"\n')
case("arrow", {"/dl?id=7": GOOD}, [], E(f"{URL}/dl?id=7 -> a.bin"), make_conf=M)
case("ro_distdir_present", {}, [put("a.bin", GOOD), ro], steps=[A, reqs, ls, rw])
case("ro_distdir_missing", {"/a.bin": GOOD}, [ro], steps=[A, reqs, ls, rw])
case("fetchcommand", {"/a.bin": GOOD}, [], make_conf='FETCHCOMMAND="/usr/bin/env wget -q -O \\"\\${DISTDIR}/\\${FILE}\\" \\"\\${URI}\\" "\n')
case("fetchcommand_fails", {"/a.bin": GOOD}, [], make_conf='FETCHCOMMAND="/bin/false \\"\\${DISTDIR}/\\${FILE}\\" \\"\\${URI}\\""\n')
case("fetchcommand_nofile", {"/a.bin": GOOD}, [], make_conf='FETCHCOMMAND="/bin/true \\"\\${FILE}\\" \\"\\${URI}\\""\n')
case("modes", {"/a.bin": GOOD}, [], steps=[A, lambda root: print("  mode", oct(os.stat(side(root) + "/distdir/a.bin").st_mode))])
