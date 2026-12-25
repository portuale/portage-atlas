import sys, os; sys.path.insert(0, "scenarios"); import merge
from merge import *

eb = {"dev-libs/a-1": {"IUSE": "x abi_x86_32 elibc_glibc elibc_musl", "SRC_URI": ""}, "dev-libs/a-2": {"IUSE": "x abi_x86_32 elibc_glibc"},
      "dev-libs/b-1": {}}
def overlay(root):
    d = os.path.dirname(root) + "/over"
    os.makedirs(d + "/profiles", exist_ok=True); os.makedirs(d + "/metadata", exist_ok=True); os.makedirs(d + "/dev-libs/c", exist_ok=True)
    open(d + "/profiles/repo_name", "w").write("over\n")
    open(d + "/metadata/layout.conf", "w").write("masters = test\nthin-manifests = true\n")
    open(d + "/dev-libs/c/c-1.ebuild", "w").write('EAPI=8\nSLOT=0\nKEYWORDS=x86\nDESCRIPTION=c\nRDEPEND="dev-libs/a"\n')
old = merge.Side.run
def run(self, argv):
    real = merge.subprocess.run
    def patched(cmd, **kw):
        kw["env"]["PORTAGE_REPOSITORIES"] += f"[over]\nlocation = {self.dir}/over\nmasters = test\n"
        if os.environ.get("CW"): kw["env"]["COLUMNWIDTH"] = os.environ["CW"]
        return real(cmd, **kw)
    merge.subprocess.run = patched
    try: return old(self, argv)
    finally: merge.subprocess.run = real
merge.Side.run = run
mc = 'USE_EXPAND="ABI_X86 ELIBC"\nUSE_EXPAND_HIDDEN="ELIBC"\n'
pre = ["=dev-libs/a-1", "--color=n", "-q", "--buildpkg"]
for o in (["-pv"], ["-p"], ["-pv", "--quiet-repo-display"], ["-pq", "--quiet-repo-display"], ["-pv", "--quiet-repo-display", "--columns"], ["-pv", "--quiet-repo-display", "--tree"]):
    merge_case("repo " + " ".join(o), [overlay, pre, ["dev-libs/c", "dev-libs/b", "--color=n", "-u", *o]], eb, make_conf=mc)
merge_case("binary", [overlay, ["=dev-libs/a-1", "--color=n", "-q", "--buildpkgonly"], ["=dev-libs/a-2", "--color=n", "-q", "--buildpkgonly"], ["dev-libs/a", "dev-libs/b", "--color=n", "-pvk"]], eb, make_conf=mc)
os.environ["CW"] = "90"
merge_case("columnwidth", [overlay, pre, ["dev-libs/c", "dev-libs/b", "--color=n", "-pv", "--columns"]], eb, make_conf=mc)
merge_case("columnwidth make.conf", [overlay, ["dev-libs/b", "--color=n", "-pv", "--columns"]], eb, make_conf=mc + 'COLUMNWIDTH="80"\n')
