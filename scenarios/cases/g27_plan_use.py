import sys; sys.path.insert(0, "scenarios"); from merge import *

d = lambda x: {"RDEPEND": x}
eb = {"dev-libs/l-1": {"IUSE": "x z"}, "dev-libs/a-1": d("dev-libs/l[x]"), "dev-libs/c-1": d("dev-libs/l[z]")}
merge_case("control: one consumer", [["dev-libs/c", "--color=n", "-pv"]], eb)
merge_case("two consumers", [["dev-libs/a", "dev-libs/c", "--color=n", "-pv"]], eb)
merge_case("two consumers, other order", [["dev-libs/c", "dev-libs/a", "--color=n", "-pv"]], eb)
