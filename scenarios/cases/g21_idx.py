import sys, time, re, gzip; from g21_remote_lib import *
E = {"dev-libs/a-1": A("1"), "dev-libs/a-2": A("2")}
P = ["-g", "-K", "-p", "-v", "--color=n", "dev-libs/a"]
G = ["-g", "-K", "-v", "--color=n", "dev-libs/a"]
def edit(fn, gz=True):
    def step(root):
        p = d(root) + "/binhost/Packages"
        t = fn(open(p).read())
        open(p, "w").write(t)
        if gz:
            with gzip.open(p + ".gz", "wt") as f: f.write(t)
        elif os.path.exists(p + ".gz"): os.unlink(p + ".gz")
    step.__name__ = "edit_index"
    return step
def hdr_add(line):
    return edit(lambda t: line + "\n" + t)
def nap(root): time.sleep(1.1)   # If-Modified-Since has a resolution of one second
def where(root):
    print("  ", side(root), sorted(os.path.relpath(os.path.join(b, f), d(root)) for b, _, fs in os.walk(d(root)) for f in fs if "gpkg" in f))
def rmroot(root): shutil.rmtree(root + "/var/cache/edb/binhost", ignore_errors=True)
def down(root): shutil.rmtree(d(root) + "/binhost")
base = [B(), publish]
which = sys.argv[1:] or ["frozen", "ttl", "gone", "file", "older", "header", "noidx"]
if "frozen" in which:
    merge_case("frozen", base + [binrepos(NS(extra="verify-signature = false\nfrozen = true")), P, B("2"), publish, P, reqs, G, reqs], E)
if "ttl" in which:
    merge_case("ttl", base + [edit(lambda t: "TTL: 3600\n" + t), binrepos(NS()), G, ["--unmerge", "-q", "--color=n", "dev-libs/a"], reqs, B("2"), publish, P, reqs], E)
if "gone" in which:
    merge_case("unreachable after cache", base + [binrepos(NS()), P, down, P, G], E)
    merge_case("unreachable, usepkg falls back to ebuild", [binrepos(NS()), ["-g", "-k", "-v", "--color=n", "dev-libs/a"]], E)
if "file" in which:
    merge_case("file-scheme", base + [binrepos(NS(), scheme="file"), P, G, dl], E)
    merge_case("file-scheme removed pkg", base + [binrepos(NS(), scheme="file"), lambda root: [os.unlink(x) for x in glob.glob(d(root) + "/binhost/dev-libs/a/*")], G, dl], E)
if "older" in which:
    merge_case("remote index older timestamp", [B("2"), publish, binrepos(NS()), P, nap, B("1"), publish, edit(lambda t: re.sub(r"(?m)^TIMESTAMP: .*$", "TIMESTAMP: 1000", t)), P, reqs], E)
if "header" in which:
    for label, fn in (("no TIMESTAMP", lambda t: re.sub(r"(?m)^TIMESTAMP: .*\n", "", t)), ("no VERSION", lambda t: re.sub(r"(?m)^VERSION: .*\n", "", t)),
                      ("VERSION 9", lambda t: re.sub(r"(?m)^VERSION: .*$", "VERSION: 9", t)), ("no PATH", lambda t: re.sub(r"(?m)^PATH: .*\n", "", t)),
                      ("no SIZE/hashes", lambda t: re.sub(r"(?m)^(SIZE|MD5|SHA1|SHA512|BLAKE2B): .*\n", "", t)), ("bad PACKAGES count", lambda t: re.sub(r"(?m)^PACKAGES: .*$", "PACKAGES: 99", t))):
        merge_case(label, base + [edit(fn), binrepos(NS()), G], E)
if "noidx" in which:
    merge_case("no Packages on server", base + [lambda root: [os.unlink(d(root) + "/binhost/" + f) for f in ("Packages.gz",) if os.path.exists(d(root) + "/binhost/" + f)] and None or (os.path.exists(d(root) + "/binhost/Packages") and os.unlink(d(root) + "/binhost/Packages")), binrepos(NS()), P], E)
