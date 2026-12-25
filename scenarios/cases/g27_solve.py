import sys; sys.path.insert(0, "scenarios"); from merge import *

d = lambda x, **k: {"RDEPEND": x, **k}
def run(label, eb, args, pre=None, **kw):
    steps = ([[*pre, "--color=n", "-q"]] if pre else []) + [[*args, "--color=n", "-pv"]]
    merge_case(label, steps, eb, **kw)

# two versions, the USE dependency only fits one configuration change
two = {"dev-libs/l-1": {"IUSE": "x"}, "dev-libs/l-2": {"IUSE": "x"}, "dev-libs/a-1": d("dev-libs/l[x]"),
       "dev-libs/b-1": d("=dev-libs/l-1"), "dev-libs/c-1": d("=dev-libs/l-2")}
run("spurious", two, ["dev-libs/a", "dev-libs/b", "dev-libs/c"])
run("spurious-write", two, ["dev-libs/a", "dev-libs/b", "dev-libs/c", "--autounmask-write"])
# the plan's USE against the change it asks for
one = {"dev-libs/l-1": {"IUSE": "x z"}, "dev-libs/a-1": d("dev-libs/l[x]"), "dev-libs/c-1": d("dev-libs/l[z]")}
run("plan-use", one, ["dev-libs/a", "dev-libs/c"])
run("plan-use-off", {"dev-libs/l-1": {"IUSE": "x +z"}, "dev-libs/a-1": d("dev-libs/l[x]"), "dev-libs/c-1": d("dev-libs/l[-z]")}, ["dev-libs/a", "dev-libs/c"])
# conflicts the handler can explain: no autounmask
inst = {"dev-libs/l-1": {"IUSE": "x"}, "dev-libs/a-1": d("dev-libs/l[x]"), "dev-libs/b-1": d("dev-libs/l[-x]")}
run("conf-use", inst, ["dev-libs/a", "dev-libs/b", "--autounmask=n"])
run("conf-use-on", inst, ["dev-libs/a", "--autounmask=n"])
run("conf-use-inst", inst, ["dev-libs/b", "--autounmask=n"], pre=["dev-libs/a"], config={"package.use": "dev-libs/l x\n"})
run("conf-ver-use", {"dev-libs/l-1": {"IUSE": "x"}, "dev-libs/l-2": {"IUSE": "x"}, "dev-libs/a-1": d("dev-libs/l[x]"),
                     "dev-libs/b-1": d("<dev-libs/l-2[-x]")}, ["dev-libs/a", "dev-libs/b", "--autounmask=n"])
run("conf-cond", {"dev-libs/l-1": {"IUSE": "x y"}, "dev-libs/a-1": d("dev-libs/l[x?,y=]", IUSE="+x y"), "dev-libs/b-1": d("dev-libs/l[-x,y?]", IUSE="+y")},
    ["dev-libs/a", "dev-libs/b", "--autounmask=n"])
run("conf-iuse-default", {"dev-libs/l-1": {"IUSE": "x"}, "dev-libs/l-2": {}, "dev-libs/a-1": d("dev-libs/l[x(+)]"), "dev-libs/b-1": d("dev-libs/l[-x(-)]"),
                     "dev-libs/c-1": d("=dev-libs/l-2")}, ["dev-libs/a", "dev-libs/b", "dev-libs/c", "--autounmask=n"])
run("conf-slotop", {"dev-libs/l-1": {"SLOT": "0/1"}, "dev-libs/l-2": {"SLOT": "0/2"}, "dev-libs/a-1": d("dev-libs/l:="), "dev-libs/b-1": d("=dev-libs/l-2"),
                    "dev-libs/c-1": d("=dev-libs/l-1")}, ["dev-libs/b", "dev-libs/c"], pre=["=dev-libs/l-1", "dev-libs/a"])
