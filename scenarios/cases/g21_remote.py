import sys; from g21_remote_lib import *
E = {"dev-libs/a-1": A("1"), "dev-libs/a-2": A("2")}
G = ["-G", "-v", "--color=n", "dev-libs/a"]
GP = ["-G", "-p", "-v", "--color=n", "dev-libs/a"]
def gz_only(root): os.unlink(d(root) + "/binhost/Packages")
def corrupt_pkg(root):
    for f in glob.glob(d(root) + "/binhost/dev-libs/**/a-1*", recursive=True):
        b = bytearray(open(f, "rb").read()); b[len(b)//2] ^= 1; open(f, "wb").write(b)
def trunc_pkg(root):
    for f in glob.glob(d(root) + "/binhost/dev-libs/**/a-1*", recursive=True):
        b = open(f, "rb").read(); open(f, "wb").write(b[:len(b)//2])
def rm_pkg(root):
    for f in glob.glob(d(root) + "/binhost/dev-libs/**/a-1*", recursive=True): os.unlink(f)
which = sys.argv[1:] or ["basic", "corrupt", "trunc", "missing", "signed"]
if "basic" in which:
    merge_case("basic", [B(), publish, binrepos(NS()), GP, reqs, G, reqs, dl, GP, reqs], E)
for name, fn in (("corrupt", corrupt_pkg), ("trunc", trunc_pkg), ("missing", rm_pkg)):
    if name in which:
        merge_case(name, [B(), publish, fn, binrepos(NS()), G, reqs, dl, G, reqs, dl], E)
if "signed" in which:
    merge_case("verify-signature-unsigned", [B(), publish, binrepos(("h", "binhost", "")), G, dl], E)
