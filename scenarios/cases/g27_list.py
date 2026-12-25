import sys; sys.path.insert(0, "scenarios"); from merge import *

eb = {
 "dev-libs/up-1": {}, "dev-libs/up-2": {},
 "dev-libs/down-1": {}, "dev-libs/down-2": {},
 "dev-libs/sl-1": {"SLOT": "1"}, "dev-libs/sl-2": {"SLOT": "2"}, "dev-libs/sl-3": {"SLOT": "3"},
 "dev-libs/sub-1": {"SLOT": "0/1"}, "dev-libs/sub-2": {"SLOT": "0/2"},
 "dev-libs/re-1": {"IUSE": "x"},
 "dev-libs/inter-1": {"PROPERTIES": "interactive"},
 "dev-libs/fr-1": {"RESTRICT": "fetch", "SRC_URI": "http://x.invalid/fr.tar"},
 "dev-libs/fr-2": {"RESTRICT": "fetch", "SRC_URI": "http://x.invalid/fr2.tar", "SLOT": "2"},
 "dev-libs/dl-1": {"SRC_URI": "http://x.invalid/dl.tar"},
}
def dist(root):
    import os
    d = os.path.dirname(root)
    with open(d + "/distdir/fr2.tar", "w") as f: f.write("x" * 5000)
    with open(d + "/repo/dev-libs/fr/Manifest", "w") as f: f.write("DIST fr.tar 2000000 SHA512 00\nDIST fr2.tar 5000 SHA512 00\n")
    with open(d + "/repo/dev-libs/dl/Manifest", "w") as f: f.write("DIST dl.tar 1234567 SHA512 00\n")
inst = ["=dev-libs/up-1", "=dev-libs/down-2", "=dev-libs/sl-1", "=dev-libs/sl-2", "=dev-libs/sub-1", "=dev-libs/re-1", "--color=n", "-q"]
tgt = ["=dev-libs/up-2", "=dev-libs/down-1", "=dev-libs/sl-3", "=dev-libs/sub-2", "=dev-libs/re-1", "dev-libs/inter", "=dev-libs/fr-1", "=dev-libs/fr-2", "dev-libs/dl"]
for opts in (["-pv"], ["-p"], ["-pv", "--columns"], ["-pq", "--columns"], ["-p", "--columns"], ["-pvO"]):
    merge_case("list " + " ".join(opts), [inst, dist, [*tgt, "--color=n", *opts]], eb)
merge_case("color", [inst, dist, [*tgt, "--color=y", "-pv"]], eb)
