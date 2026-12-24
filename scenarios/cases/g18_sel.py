import sys, os; from g18_lib import *
def w(rel, text):
    def f(root):
        os.makedirs(os.path.dirname(root + rel), exist_ok=True); open(root + rel, "w").write(text)
    f.__name__ = "write " + rel
    return f
W = "/var/lib/portage/world"; WS = "/var/lib/portage/world_sets"
two = {"dev-libs/a-1": p(name="a"), "dev-libs/b-1": p(name="b")}
merge_case("elog-replay", [I("=dev-libs/a-1"), I("-C", "dev-libs/a"), I("=dev-libs/a-1"), I("-C", "dev-libs/a")],
  {"dev-libs/a-1": p('pkg_prerm() { ewarn msg-from-prerm; }')})
merge_case("unmerge-set", [I("=dev-libs/a-1", "=dev-libs/b-1"), w(WS, "@mine\n"), I("-C", "@mine")], two,
  config={"sets/mine": "dev-libs/a\n"})
merge_case("world-comment", [I("=dev-libs/a-1", "=dev-libs/b-1"), w(W, "# keep me\ndev-libs/a\ndev-libs/b\n"), I("-C", "dev-libs/a")], two)
merge_case("deselect-n", [I("=dev-libs/a-1"), I("-C", "dev-libs/a", "--deselect=n")], two)
merge_case("vdb-path-arg", [I("=dev-libs/a-1"), lambda_ := None] if False else [I("=dev-libs/a-1"), I("-C", "dev-libs/a", "dev-libs/nothere")], two)
merge_case("wildcard-and-bare", [I("=dev-libs/a-1", "=dev-libs/b-1"), I("-C", "a"), I("-C", "dev-libs/*")], two)
merge_case("bad-version-atom", [I("=dev-libs/a-1"), I("-C", ">=dev-libs/a-2")], two)
merge_case("depclean-empty-world", [I("-1", "=dev-libs/a-1"), I("--depclean")], two)
merge_case("depclean-world-b", [I("=dev-libs/b-1"), I("-1", "=dev-libs/a-1"), I("--depclean")], two)
slots = {"dev-libs/a-1": p(name="a1", SLOT="1"), "dev-libs/a-2": p(name="a2", SLOT="2"), "dev-libs/b-1": p(name="b")}
merge_case("prune", [I("=dev-libs/b-1"), I("-1", "=dev-libs/a-1", "=dev-libs/a-2"), I("--prune", "dev-libs/a")], slots)
merge_case("prune-world-slot", [I("=dev-libs/a-1", "=dev-libs/a-2"), w(W, "dev-libs/a:1\n"), I("--prune", "dev-libs/a")], slots)
merge_case("clean", [I("=dev-libs/a-1", "=dev-libs/a-2"), I("--clean")], slots)
merge_case("rage-clean", [I("=dev-libs/a-1"), I("--rage-clean", "dev-libs/a")], two)
merge_case("jobs", [I("=dev-libs/a-1", "=dev-libs/b-1"), I("-C", "dev-libs/a", "dev-libs/b", "--jobs=2")], two)
merge_case("unmerge-backup", [I("=dev-libs/a-1"), I("-C", "dev-libs/a")], two, make_conf='FEATURES="${FEATURES} unmerge-backup"\n')
