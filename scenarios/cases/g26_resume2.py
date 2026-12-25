import sys; sys.path.insert(0, "scenarios/cases"); from g26_lib import *
import os, json
def pkgs(root):
    print("--- pkgdir", who(root), sorted(f for d, _, fs in os.walk(side(root) + "/pkgdir") for f in fs))
def state(root):
    print("--- installed", who(root), sorted(os.listdir(root + "/var/db/pkg/dev-libs")) if os.path.isdir(root + "/var/db/pkg/dev-libs") else [])
    for p in (side(root) + "/vartmp/_cache/edb/mtimedb", root + "/var/cache/edb/mtimedb"):
        if os.path.exists(p):
            d = json.load(open(p)).get("resume")
            print("--- saved", who(root), d and ([x[2] for x in d["mergelist"]], d["myopts"]))
            break
F = 'src_compile() { die boom; }'
e = {"dev-libs/a-1": pkg(INST), "dev-libs/bad-1": pkg(F), "dev-libs/bad2-1": pkg(F), "dev-libs/z-1": pkg(INST)}
merge_case("control_buildpkg", [["dev-libs/a", "--buildpkg", "--color=n"], pkgs], e)
merge_case("resume_buildpkg", [["dev-libs/bad", "dev-libs/a", "--buildpkg", "--color=n"], state, ["--resume", "--skipfirst", "--color=n"], pkgs], e)
# --keep-going given to --resume itself
merge_case("resume_keepgoing_cli", [["dev-libs/bad", "dev-libs/bad2", "dev-libs/z", "--color=n"], ["--resume", "--skipfirst", "--keep-going", "--color=n"], state], e)
merge_case("resume_keepgoing_env", [["dev-libs/bad", "dev-libs/bad2", "dev-libs/z", "--color=n"], ["--resume", "--keep-going", "--color=n"], state], e)
# --jobs saved: a failing and two 4 s builds
s = dict(e, **{"dev-libs/y-1": pkg('src_compile() { sleep 4; }\n' + INST), "dev-libs/z-1": pkg('src_compile() { sleep 4; }\n' + INST)})
merge_case("resume_jobs", [["dev-libs/bad", "dev-libs/y", "dev-libs/z", "--jobs=3", "--color=n"], state, ["--resume", "--skipfirst", "--color=n"], state], s)
