import sys; sys.path.insert(0, "scenarios"); from merge import *

eb = {"dev-libs/fr-1": {"RESTRICT": "fetch", "SRC_URI": "http://127.0.0.1:1/fr.tar",
      "BODY": 'pkg_nofetch() { einfo "DOWNLOAD fr.tar BY HAND from example.org/licence"; }'}}
def manifest(root):
    import os
    with open(os.path.dirname(root) + "/repo/dev-libs/fr/Manifest", "w") as f: f.write("DIST fr.tar 100 SHA512 00\n")
merge_case("pretend", [manifest, ["dev-libs/fr", "-p", "--color=n"]], eb)
merge_case("ask-less merge", [manifest, ["dev-libs/fr", "--color=n"]], eb)
