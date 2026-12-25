import sys; sys.path.insert(0, "scenarios"); from merge import *

d = lambda x, **k: {"RDEPEND": x, **k}
def run(label, eb, args, **kw):
    merge_case(label, [[*args, "--color=n", "-pv"]], eb, **kw)

L = {"dev-libs/l-1": {}, "dev-libs/l-2": {}}
run("cond parent", {**L, "dev-libs/a-1": d("x? ( =dev-libs/l-1 )", IUSE="+x"), "dev-libs/b-1": d("=dev-libs/l-2")}, ["dev-libs/a", "dev-libs/b"])
run("cond both", {**L, "dev-libs/a-1": d("x? ( =dev-libs/l-1 ) !x? ( dev-libs/l )", IUSE="+x"), "dev-libs/b-1": d("y? ( =dev-libs/l-2 )", IUSE="+y")}, ["dev-libs/a", "dev-libs/b"])
run("use instances", {"dev-libs/l-1": {"IUSE": "x"}, "dev-libs/l-2": {"IUSE": "x"}, "dev-libs/a-1": d("dev-libs/l[x?]", IUSE="+x"), "dev-libs/b-1": d("<dev-libs/l-2"), "dev-libs/c-1": d(">=dev-libs/l-2")},
    ["dev-libs/a", "dev-libs/b", "dev-libs/c"], config={"package.use": "dev-libs/l x\n"})
run("or-alt", {**L, "dev-libs/m-1": {}, "dev-libs/a-1": d("|| ( =dev-libs/l-1 dev-libs/m )"), "dev-libs/b-1": d("=dev-libs/l-2")}, ["dev-libs/a", "dev-libs/b"])
run("three versions two slots", {"dev-libs/l-1": {}, "dev-libs/l-2": {}, "dev-libs/k-1": {"SLOT": "1"}, "dev-libs/k-2": {"SLOT": "1"},
     "dev-libs/a-1": d("=dev-libs/l-1 =dev-libs/k-1"), "dev-libs/b-1": d("=dev-libs/l-2 =dev-libs/k-2")}, ["dev-libs/a", "dev-libs/b"])
run("star rev", {"dev-libs/l-1.0": {}, "dev-libs/l-1.0-r1": {}, "dev-libs/l-2.0": {}, "dev-libs/a-1": d("=dev-libs/l-1*"), "dev-libs/b-1": d(">=dev-libs/l-1.0-r1:0="),
    "dev-libs/c-1": d(">=dev-libs/l-2")}, ["dev-libs/a", "dev-libs/b", "dev-libs/c"])
