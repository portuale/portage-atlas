import sys; sys.path.insert(0, "scenarios/cases"); from g26_lib import *
import os
def fix(root):
    p = side(root) + "/repo/dev-libs/bad/bad-1.ebuild"
    t = open(p).read().replace("die boom", "true")
    open(p, "w").write(t)
e = {"dev-libs/bad-1": pkg('src_compile() { die boom; }\n' + INST),
     "dev-libs/y-1": pkg(INST, RDEPEND="dev-libs/bad"), "dev-libs/z-1": pkg(INST, RDEPEND="dev-libs/bad")}
merge_case("resume_restores_jobs", [["dev-libs/y", "dev-libs/z", "--jobs=3", "--color=n"], fix, ["--resume", "--color=n"]], e)
