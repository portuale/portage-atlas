import sys, os, hashlib; from g23_lib import *
P = "REPO/dev-libs/a/a-1.ebuild"
E = {"dev-libs/a-1": {"IUSE": "x", "REQUIRED_USE": "x", "BODY": 'src_compile() { echo "@@ compiled despite REQUIRED_USE"; }\nS="${WORKDIR}"'}}
def cache(root):
    repo = os.path.dirname(root) + "/repo"
    md5 = hashlib.md5(open(repo + "/dev-libs/a/a-1.ebuild", "rb").read()).hexdigest()
    os.makedirs(repo + "/metadata/md5-cache/dev-libs", exist_ok=True)
    open(repo + "/metadata/md5-cache/dev-libs/a-1", "w").write("DEFINED_PHASES=compile\nDESCRIPTION=x\nEAPI=8\nIUSE=x\nKEYWORDS=x86\nREQUIRED_USE=x\nSLOT=0\n_md5_=%s\n" % md5)
merge_case("no md5-cache", [["ebuild", P, "manifest"], ["ebuild", P, "compile"]], E)
merge_case("control: with md5-cache", [["ebuild", P, "manifest"], cache, ["ebuild", P, "compile"]], E)
merge_case("control: emerge, no md5-cache", [["=dev-libs/a-1", "--color=n"]], E)
