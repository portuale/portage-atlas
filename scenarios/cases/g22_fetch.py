import sys; from g22_lib import *

GOOD = b"G" * 5000
BAD = b"B" * 5000
BIG = bytes(range(256)) * 2000   # 512000 bytes
P = "dev-libs/a"
E = lambda src=None, **k: {"dev-libs/a-1": simple(src or f"{URL}/a.bin", **k)}
want = set(sys.argv[1:])


def run(label, server, pre, ebuilds=None, make_conf="", man=None, argv=None, **kw):
    if want and label not in want:
        return
    FILES.clear(); CUT.clear(); LOG.clear()
    cut = server.pop("__cut__", None)
    FILES.update(server)
    CUT.update(cut or {})
    lines = man if man is not None else [dist_line("a.bin", GOOD)]
    merge_case(label, [manifest(P, *lines), *pre, argv or ["=dev-libs/a-1", "--color=n", "--quiet-build=y"], reqs, ls],
               ebuilds or E(), make_conf=make_conf, **kw)


# side effect order: portage runs first, then portuale; `reqs`/`ls` print portage then portuale.
run("control", {"/a.bin": GOOD}, [])
run("server_tampered", {"/a.bin": BAD}, [])
run("distdir_corrupt_samesize", {"/a.bin": GOOD}, [put("a.bin", BAD)])
run("distdir_corrupt_short", {"/a.bin": GOOD}, [put("a.bin", BAD[:100])])
run("distdir_corrupt_long", {"/a.bin": GOOD}, [put("a.bin", BAD + BAD)])
run("distdir_good_partial", {"/a.bin": GOOD}, [put("a.bin", GOOD[:100])])
run("distdir_empty", {"/a.bin": GOOD}, [put("a.bin", b"")])
run("dropped_big", {"/a.bin": BIG, "__cut__": {"/a.bin": 400000}}, [], man=[dist_line("a.bin", BIG)])
run("partial_big_server_down", {}, [put("a.bin", BIG[:400000])], man=[dist_line("a.bin", BIG)])
run("partial_big_resume", {"/a.bin": BIG}, [put("a.bin", BIG[:400000])], man=[dist_line("a.bin", BIG)])
run("not_in_manifest", {"/a.bin": GOOD}, [], man=[])
run("not_in_manifest_present", {}, [put("a.bin", GOOD)], man=[])
run("sha256_only", {"/a.bin": GOOD}, [], man=[dist_line("a.bin", GOOD, ["SHA256"])])
run("filter_blake", {"/a.bin": GOOD}, [], make_conf='PORTAGE_CHECKSUM_FILTER="-* SHA512"\n',
    man=[dist_line("a.bin", BAD).split(" SHA512")[0] + " SHA512" + dist_line("a.bin", GOOD).split(" SHA512")[1]])
