import sys, os; sys.path.insert(0, "scenarios"); from merge import *

d = lambda x, **k: {"RDEPEND": x, **k}
def use(flags):
    def set_use(root):
        p = os.path.dirname(root) + "/conf/etc/portage/package.use"
        with open(p, "w") as f: f.write(flags + "\n")
    return set_use
def run(label, eb, pre, args, before="", after="dev-libs/l x"):
    merge_case(label, [use(before), [*pre, "--color=n", "-q"], use(after), [*args, "--color=n", "-pv"]], eb)

eb = {"dev-libs/l-1": {"IUSE": "x"}, "dev-libs/a-1": d("dev-libs/l[-x]"), "dev-libs/b-1": d("dev-libs/l[x]")}
run("installed -x parent", eb, ["dev-libs/a"], ["dev-libs/b"])
run("installed -x parent, autounmask=n world", eb, ["dev-libs/a"], ["dev-libs/b", "-uD", "--autounmask=n"])
ebc = {"dev-libs/l-1": {"IUSE": "x"}, "dev-libs/a-1": d("dev-libs/l[x=]", IUSE="x"), "dev-libs/b-1": d("dev-libs/l[x]")}
run("installed conditional parent", ebc, ["dev-libs/a"], ["dev-libs/b"])
ebv = {"dev-libs/l-1": {"IUSE": "x"}, "dev-libs/l-2": {"IUSE": "x"}, "dev-libs/a-1": d("<dev-libs/l-2[-x]"), "dev-libs/b-1": d(">=dev-libs/l-2[x]")}
run("installed parent, version and use", ebv, ["dev-libs/a"], ["dev-libs/b"])
# control: the same request with no installed parent pinning -x
merge_case("control without a", [use(""), ["dev-libs/l", "--color=n", "-q"], use("dev-libs/l x"), ["dev-libs/b", "--color=n", "-pv"]], eb)
