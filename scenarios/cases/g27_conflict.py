import sys; sys.path.insert(0, "scenarios"); from merge import *

d = lambda x, **k: {"RDEPEND": x, **k}
def run(label, eb, args, pre=None, **kw):
    steps = ([[*pre, "--color=n", "-q"]] if pre else []) + [[*args, "--color=n", "-pv"]]
    merge_case(label, steps, eb, **kw)

L = {"dev-libs/l-1": {}, "dev-libs/l-2": {}, "dev-libs/l-3": {}}
run("ver", {**L, "dev-libs/a-1": d("=dev-libs/l-1"), "dev-libs/b-1": d("=dev-libs/l-2")}, ["dev-libs/a", "dev-libs/b"])
run("range", {**L, "dev-libs/a-1": d("<dev-libs/l-2"), "dev-libs/b-1": d(">=dev-libs/l-2"), "dev-libs/c-1": d("~dev-libs/l-1 >=dev-libs/l-1")}, ["dev-libs/a", "dev-libs/b", "dev-libs/c"])
use = {"dev-libs/l-1": {"IUSE": "x y z"}, "dev-libs/a-1": d("dev-libs/l[x,y]"), "dev-libs/b-1": d("dev-libs/l[-x]"), "dev-libs/c-1": d("dev-libs/l[z]")}
run("use", use, ["dev-libs/a", "dev-libs/b", "dev-libs/c"])
run("use-cond", {"dev-libs/l-1": {"IUSE": "x"}, "dev-libs/a-1": d("dev-libs/l[x?]", IUSE="+x"), "dev-libs/b-1": d("dev-libs/l[x=]", IUSE="x")}, ["dev-libs/a", "dev-libs/b"])
run("use-ver", {"dev-libs/l-1": {"IUSE": "x"}, "dev-libs/l-2": {"IUSE": "x"}, "dev-libs/a-1": d("dev-libs/l[x]"), "dev-libs/b-1": d("=dev-libs/l-1"), "dev-libs/c-1": d("=dev-libs/l-2")}, ["dev-libs/a", "dev-libs/b", "dev-libs/c"])
many = {**L, **{f"dev-libs/p{i}-1": d("=dev-libs/l-1") for i in range(8)}, "dev-libs/q-1": d("=dev-libs/l-2")}
run("many", many, [*[f"dev-libs/p{i}" for i in range(8)], "dev-libs/q"])
run("many-verbose-conflicts", many, [*[f"dev-libs/p{i}" for i in range(8)], "dev-libs/q", "--verbose-conflicts"])
run("installed", {**L, "dev-libs/a-1": d("=dev-libs/l-1"), "dev-libs/b-1": d("=dev-libs/l-2")}, ["dev-libs/b"], pre=["dev-libs/a"])
run("slotop", {"dev-libs/l-1": {"SLOT": "0/1"}, "dev-libs/l-2": {"SLOT": "0/2"}, "dev-libs/a-1": d("dev-libs/l:0/1="), "dev-libs/b-1": d(">=dev-libs/l-2")}, ["dev-libs/a", "dev-libs/b"])
run("repo-arg", {**L, "dev-libs/a-1": d("=dev-libs/l-1:0")}, ["dev-libs/a", "=dev-libs/l-2"])
