import sys; sys.path.insert(0, "scenarios"); from merge import *

d = lambda x, **k: {"RDEPEND": x, **k}
def run(label, eb, args, pre=(), **kw):
    merge_case(label, [*[[*p, "--color=n", "-q"] for p in pre], [*args, "--color=n"]], eb, **kw)

L = {"dev-libs/l-1": {}, "dev-libs/l-2": {}}
run("skipped update", {**L, "dev-libs/a-1": d("<dev-libs/l-2")}, ["@world", "-puDv"], pre=[["=dev-libs/l-1", "dev-libs/a"]])
run("skipped update use", {"dev-libs/l-1": {"IUSE": "x"}, "dev-libs/l-2": {"IUSE": "x"}, "dev-libs/a-1": d("dev-libs/l[x]"), "dev-libs/c-1": d("<dev-libs/l-2")},
    ["@world", "-puDv"], pre=[["=dev-libs/l-1", "dev-libs/a", "dev-libs/c"]], config={"package.use": "dev-libs/l x\n"})
run("skipped missing dep", {"dev-libs/l-1": {}, "dev-libs/l-2": d("dev-libs/nothere"), "dev-libs/a-1": {}}, ["@world", "-puDv"], pre=[["=dev-libs/l-1", "dev-libs/a"]])
run("skipped masked dep", {"dev-libs/l-1": {}, "dev-libs/l-2": d("dev-libs/m"), "dev-libs/m-1": {"KEYWORDS": "~x86"}}, ["@world", "-puDv", "--autounmask=n"], pre=[["=dev-libs/l-1"]])
run("skipped use dep", {"dev-libs/l-1": {}, "dev-libs/l-2": d("dev-libs/m[y]"), "dev-libs/m-1": {"IUSE": "y"}}, ["@world", "-puDv", "--autounmask=n"], pre=[["=dev-libs/l-1"]])
# a blocker satisfied by an uninstall
run("block satisfied", {"dev-libs/o-1": {}, "dev-libs/n-1": d("!dev-libs/o"), "dev-libs/s-1": {}, "dev-libs/s-2": d("!<dev-libs/s-2")},
    ["dev-libs/n", "-pv"], pre=[["dev-libs/o"]])
run("block replaced-by", {"dev-libs/o-1": {}, "dev-libs/o-2": {}, "dev-libs/n-1": d("!<dev-libs/o-2")}, ["dev-libs/n", "dev-libs/o", "-pv"], pre=[["=dev-libs/o-1"]])
run("block replaced-by tree", {"dev-libs/o-1": {}, "dev-libs/o-2": {}, "dev-libs/n-1": d("!<dev-libs/o-2 dev-libs/o")}, ["dev-libs/n", "-puvDt"], pre=[["=dev-libs/o-1"]])
# several installed slots as the old version, and a downgrade across slots
sl = {f"dev-libs/s-{v}": {"SLOT": str(v)} for v in (1, 2, 3, 4)}
run("newslot older", sl, ["=dev-libs/s-2", "-pv"], pre=[["=dev-libs/s-3", "=dev-libs/s-4"]])
run("newslot columns", sl, ["=dev-libs/s-2", "-pv", "--columns"], pre=[["=dev-libs/s-3", "=dev-libs/s-4"]])
