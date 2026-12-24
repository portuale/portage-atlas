import sys; from g22_lib import *

GOOD = b"G" * 5000
P = "dev-libs/a"
A = ["=dev-libs/a-1", "--color=n", "--quiet-build=y"]
FILES["/a.bin"] = GOOD
M = manifest(P, dist_line("a.bin", GOOD))
E = {"dev-libs/a-1": simple(f"{URL}/a.bin")}
# g22_lib exports DISTDIR; the first two cases must read it from make.conf only.
EXTRA.clear()
# control: --fetchonly honours make.conf DISTDIR; the merge that follows must reuse the file.
merge_case("fetchonly_then_merge", [M, ["-f", *A], reqs, ls, A, reqs, ls], E)
# the file is placed by hand, as RESTRICT=fetch asks.
merge_case("restrict_fetch_file_in_distdir", [M, put("a.bin", GOOD), A, reqs],
           {"dev-libs/a-1": simple(f"{URL}/a.bin", extra='RESTRICT="fetch"')})
# control: the same with DISTDIR also in the calling environment.
EXTRA["DISTDIR"] = "@/distdir"
merge_case("restrict_fetch_env_distdir", [M, put("a.bin", GOOD), A, reqs],
           {"dev-libs/a-1": simple(f"{URL}/a.bin", extra='RESTRICT="fetch"')})
