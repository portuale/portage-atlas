import sys, os; from g18_lib import *
def system(root): open(os.path.dirname(root) + "/repo/profiles/p/packages", "w").write("*dev-libs/a\n")
two = {"dev-libs/a-1": p(), "dev-libs/b-1": p(name="b")}
for s in ("@system", "@installed", "@world", "@selected", "@profile"):
    merge_case("unmerge " + s, [system, I("=dev-libs/a-1", "=dev-libs/b-1"), I("-C", s)], two)
