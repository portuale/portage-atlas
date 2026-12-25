import sys; sys.path.insert(0, "scenarios"); from merge import *

d = lambda x: {"RDEPEND": x}
eb = {
 "dev-libs/top-1": d("dev-libs/leaf"), "dev-libs/top-2": d("dev-libs/leaf"),
 "dev-libs/leaf-1": {},
 "dev-libs/x-1": d("dev-libs/inst"), "dev-libs/inst-1": d("dev-libs/deep"), "dev-libs/deep-1": {}, "dev-libs/deep-2": {},
 "dev-libs/a-1": d("dev-libs/x dev-libs/leaf"),
}
# x and inst stay installed; only deep (below them) and the new packages are merged.
merge_case("deep below installed", [["dev-libs/x", "=dev-libs/deep-1", "--color=n", "-q"], ["dev-libs/a", "--color=n", "-pvuDt"]], eb)
# @world walk: the only update is three levels down.
merge_case("world deep", [["dev-libs/x", "=dev-libs/deep-1", "--color=n", "-q"], ["@world", "--color=n", "-pvuDt"]], eb)
merge_case("world deep verbose-unordered", [["dev-libs/x", "=dev-libs/deep-1", "--color=n", "-q"], ["@world", "--color=n", "-pvuDt", "--unordered-display"]], eb)
