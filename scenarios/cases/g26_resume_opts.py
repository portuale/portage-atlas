import sys; sys.path.insert(0, "scenarios/cases"); from g26_lib import *
import os, subprocess
def pkgs(root):
    print("--- pkgdir", who(root), sorted(f for d, _, fs in os.walk(side(root) + "/pkgdir") for f in fs))
e = {"dev-libs/a-1": pkg(INST, DEPEND="", RDEPEND=""), "dev-libs/bad-1": pkg('src_compile() { die boom; }'),
     "dev-libs/bad2-1": pkg('src_compile() { die boom2; }'), "dev-libs/z-1": pkg(INST)}
# bad is first on the command line, so it is built first and stops the run
merge_case("resume_buildpkg", [["dev-libs/bad", "dev-libs/a", "--buildpkg", "--color=n"], pkgs, ["--resume", "--skipfirst", "--color=n"], pkgs], e)
merge_case("resume_keepgoing_jobs", [["dev-libs/bad", "dev-libs/bad2", "dev-libs/z", "--jobs=1", "--load-average=50", "--color=n", "--quiet-build=y"],
                                     ["--resume", "--color=n"]], e)
merge_case("resume_quietfail", [["dev-libs/bad", "dev-libs/bad2", "dev-libs/z", "--color=n", "--verbose"], ["--resume", "--skipfirst", "--keep-going", "--color=n"]], e)
