import sys; sys.path.insert(0, "scenarios/cases"); from g26_lib import *
import os
OK = INST
FAIL = 'src_compile() { die boom; }'
ebuilds = {"dev-libs/a-1": pkg(OK), "dev-libs/bad-1": pkg(FAIL),
           "dev-libs/needbad-1": pkg(OK, RDEPEND="dev-libs/bad"),
           "dev-libs/z-1": pkg(OK)}
def world(root):
    p = root + "/var/lib/portage/world"
    print("--- world", who(root), open(p).read().split() if os.path.exists(p) else None)
def mtimedb(root):
    import json
    for p in (side(root) + "/vartmp/_cache/edb/mtimedb", root + "/var/cache/edb/mtimedb"):
        if os.path.exists(p):
            d = json.load(open(p))
            for k in ("resume", "resume_backup"):
                if k in d:
                    print("---", who(root), k, "favorites", d[k].get("favorites"), "list", [x[2] for x in d[k]["mergelist"]],
                          "opts", sorted(d[k]["myopts"]))
                else:
                    print("---", who(root), k, None)
            return
    print("---", who(root), "no mtimedb")
base = ["dev-libs/a", "dev-libs/needbad", "dev-libs/z", "--color=n"]
merge_case("keepgoing", [base + ["--keep-going"], world, mtimedb, ["--resume", "--pretend", "--color=n"], ["--resume", "--skipfirst", "--color=n"], world, mtimedb], ebuilds)
merge_case("stop", [base, world, mtimedb, ["--resume", "--skipfirst", "--color=n"], world, mtimedb], ebuilds)
merge_case("jobs_keepgoing", [base + ["--keep-going", "--jobs=3"], world, mtimedb], ebuilds)
merge_case("jobs_stop", [base + ["--jobs=3"], world, mtimedb], ebuilds)
# the failing job is faster than the good ones: what happens to the running ones
slow = dict(ebuilds, **{"dev-libs/a-1": pkg('src_compile() { sleep 8; }\n' + INST), "dev-libs/z-1": pkg('src_compile() { sleep 8; }\n' + INST),
                        "dev-libs/bad-1": pkg('src_compile() { sleep 2; die boom; }'),
                        "dev-libs/later-1": pkg(INST)})
merge_case("jobs_stop_slow", [["dev-libs/a", "dev-libs/bad", "dev-libs/z", "--color=n", "--jobs=3"], world, mtimedb], slow)
merge_case("resume_opts", [["dev-libs/a", "dev-libs/bad", "dev-libs/needbad", "dev-libs/z", "--color=n", "--jobs=3", "--keep-going", "--oneshot", "--quiet-build=n"], mtimedb], ebuilds)
