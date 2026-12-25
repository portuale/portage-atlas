import sys; sys.path.insert(0, "scenarios"); from merge import *

D = lambda x, **k: {"DEPEND": x, "RDEPEND": "", **k}
def run(label, eb, args, **kw):
    merge_case(label, [[*args, "--color=n", "-pv"]], eb, **kw)

run("one-flag", {"dev-libs/a-1": D("x? ( dev-libs/b )", IUSE="+x"), "dev-libs/b-1": D("dev-libs/a")}, ["dev-libs/a"])
run("two-flags", {"dev-libs/a-1": D("x? ( dev-libs/b ) y? ( dev-libs/b )", IUSE="+x +y"), "dev-libs/b-1": D("dev-libs/a")}, ["dev-libs/a"])
run("negated", {"dev-libs/a-1": D("!x? ( dev-libs/b )", IUSE="x"), "dev-libs/b-1": D("dev-libs/a")}, ["dev-libs/a"])
run("required-use", {"dev-libs/a-1": D("x? ( dev-libs/b )", IUSE="+x y", REQUIRED_USE="^^ ( x y )"), "dev-libs/b-1": D("dev-libs/a")}, ["dev-libs/a"])
run("forced", {"dev-libs/a-1": D("x? ( dev-libs/b )", IUSE="x"), "dev-libs/b-1": D("dev-libs/a")}, ["dev-libs/a"], config={"profile/use.force": "x\n"})
run("parent-use-dep", {"dev-libs/a-1": D("x? ( dev-libs/b )", IUSE="+x"), "dev-libs/b-1": D("dev-libs/a[x]")}, ["dev-libs/a"])
run("masked-alt", {"dev-libs/a-1": D("|| ( dev-libs/m dev-libs/b )"), "dev-libs/m-1": D("", KEYWORDS="~x86"), "dev-libs/b-1": D("dev-libs/a")}, ["dev-libs/a"])
run("masked-alt-pmask", {"dev-libs/a-1": D("|| ( dev-libs/m dev-libs/n dev-libs/b )"), "dev-libs/m-1": D(""), "dev-libs/n-1": D("", LICENSE="EULA"), "dev-libs/b-1": D("dev-libs/a")}, ["dev-libs/a"],
    config={"package.mask": "dev-libs/m\n"}, make_conf='ACCEPT_LICENSE="-*"\n')
run("three", {"dev-libs/a-1": D("dev-libs/b"), "dev-libs/b-1": D("dev-libs/c"), "dev-libs/c-1": D("z? ( dev-libs/a )", IUSE="+z")}, ["dev-libs/a"])
run("self", {"dev-libs/a-1": D("x? ( dev-libs/a )", IUSE="+x")}, ["dev-libs/a"])
run("tree-rdep", {"dev-libs/a-1": D("dev-libs/b"), "dev-libs/b-1": {"PDEPEND": "dev-libs/a", "DEPEND": "dev-libs/a"}}, ["dev-libs/a"])
