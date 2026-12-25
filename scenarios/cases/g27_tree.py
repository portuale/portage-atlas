import sys; sys.path.insert(0, "scenarios"); from merge import *

d = lambda x, **k: {"RDEPEND": x, "DEPEND": "", **k}
eb = {
 "dev-libs/top-1": d("dev-libs/mid dev-libs/other"),
 "dev-libs/mid-1": d("dev-libs/leaf"),
 "dev-libs/other-1": d("dev-libs/leaf dev-libs/inst"),
 "dev-libs/leaf-1": {}, "dev-libs/inst-1": d("dev-libs/deep"), "dev-libs/deep-1": {}, "dev-libs/deep-2": {},
 "dev-libs/top2-1": d("dev-libs/mid dev-libs/top"),
 "dev-libs/old-1": {},
 "dev-libs/new-1": d("!dev-libs/old"),
 "dev-libs/soft-1": d("!!dev-libs/old2"), "dev-libs/old2-1": {},
 "dev-libs/w-1": d("!dev-libs/new"),
}
inst = ["=dev-libs/inst-1", "=dev-libs/deep-1", "dev-libs/old", "dev-libs/old2", "--color=n", "-q"]
for opts in (["-pv", "--tree"], ["-pv", "--tree", "--unordered-display"], ["-puvDt"], ["-pq", "--tree"], ["-pv", "--tree", "--columns"]):
    merge_case("tree " + " ".join(opts), [inst, ["dev-libs/top2", "dev-libs/top", "--color=n", *opts]], eb)
for opts in (["-pv"], ["-pv", "--tree"], ["-pq"], ["-pq", "--columns"]):
    merge_case("block " + " ".join(opts), [inst, ["dev-libs/new", "dev-libs/soft", "--color=n", *opts]], eb)
merge_case("block-unsat", [["dev-libs/new", "--color=n", "-q"], ["dev-libs/w", "--color=n", "-pv"], ["dev-libs/w", "dev-libs/old", "--color=n", "-pv"]], eb)
