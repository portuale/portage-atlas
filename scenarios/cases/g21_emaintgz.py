# run with G21_NOROOT=1 (sestante emaint reads PKGDIR below ROOT, see g21_index.py emaint-*)
import sys, gzip; from g21_lib import *
E = {"dev-libs/a-1": A("1"), "dev-libs/a-2": A("2")}
def rm2(root): os.unlink(glob.glob(pk(root) + "/dev-libs/**/a-2*", recursive=True)[0])
def both(root):
    for n, o in (("Packages", open), ("Packages.gz", gzip.open)):
        print("  ", side(root), n, [l for l in o(pk(root) + "/" + n, "rt").read().splitlines() if l.startswith("CPV")])
B = lambda v: ["-B", f"=dev-libs/a-{v}", "--color=n", "-q"]
merge_case("emaint gz", [B("1"), B("2"), rm2, ["emaint", "binhost", "--fix"], both], E)
