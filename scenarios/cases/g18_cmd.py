import sys, os; from g18_lib import *
E = "%D/repo/dev-libs/a/a-1.ebuild"
for phase in ("pkg_prerm", "pkg_postrm"):
    merge_case("ebuild-unmerge-die-" + phase, [I("=dev-libs/a-1"), ["ebuild", E, "unmerge"]], {"dev-libs/a-1": p(phase + '() { die boom; }')})
merge_case("ebuild-unmerge-control", [I("=dev-libs/a-1"), ["ebuild", E, "unmerge"]], {"dev-libs/a-1": p()})
merge_case("vdb-dir-arg", [I("=dev-libs/a-1"), I("-C", "%D/root/var/db/pkg/dev-libs/a-1")], {"dev-libs/a-1": p()})
def system(root): open(os.path.dirname(root) + "/repo/profiles/p/packages", "w").write("*dev-libs/a\n")
merge_case("system-pkg", [system, I("=dev-libs/a-1"), I("-C", "dev-libs/a", "-p"), I("-C", "@system", "-p"), I("--depclean")], {"dev-libs/a-1": p()})
