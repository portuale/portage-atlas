import sys; from g21_lib import *
E = {"dev-libs/a-1": A("1"), "dev-libs/a-2": A("2")}
B = lambda v="1", *o: ["-B", f"=dev-libs/a-{v}", "--color=n", "-q", *o]
P = ["-K", "-p", "-v", "--color=n", "dev-libs/a"]
def rm1(root): os.unlink(sorted(glob.glob(pk(root) + "/dev-libs/**/a-1*", recursive=True))[0])
which = sys.argv[1:] or ["multi", "single", "emaint"]
if "multi" in which:
    merge_case("multi", [B(), B(), files, index, rm1, B(), files, index, P], E)
if "single" in which:
    merge_case("single", [B(), B(), files, index, B("2"), rm1, B("2"), files, index],
               E, make_conf='FEATURES="${FEATURES} -binpkg-multi-instance"\n')
if "emaint" in which:
    def keep(root): shutil.copy(pk(root) + "/Packages", d(root) + "/idx1")
    def old(root): shutil.copy(d(root) + "/idx1", pk(root) + "/Packages")
    merge_case("emaint-added", [B(), keep, B("2"), old, ["emaint", "binhost", "--check"], ["emaint", "binhost", "--fix"], index, P], E)
    merge_case("emaint-removed", [B(), B("2"), rm1, ["emaint", "binhost", "--check"], ["emaint", "binhost", "--fix"], index, P], E)
