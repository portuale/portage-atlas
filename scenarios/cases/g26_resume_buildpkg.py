import sys; sys.path.insert(0, "scenarios/cases"); from g26_lib import *
import os
def pkgs(root):
    print("--- pkgdir", who(root), sorted(f for d, _, fs in os.walk(side(root) + "/pkgdir") for f in fs))
e = {"dev-libs/a-1": pkg(INST), "dev-libs/bad-1": pkg('src_compile() { die boom; }')}
steps = [["dev-libs/bad", "dev-libs/a", "--color=n"], ["--resume", "--skipfirst", "--color=n"], pkgs]
merge_case("features_buildpkg", steps, e, make_conf='FEATURES="${FEATURES} buildpkg"\n')
merge_case("cli_buildpkg", [steps[0], ["--resume", "--skipfirst", "--buildpkg", "--color=n"], pkgs], e)
