import sys; sys.path.insert(0, "scenarios/cases"); from g26_lib import *
import os
def state(root):
    print("--- installed", who(root), sorted(os.listdir(root + "/var/db/pkg/dev-libs")) if os.path.isdir(root + "/var/db/pkg/dev-libs") else [])
e = {"dev-libs/a-1": pkg(INST), "dev-libs/p-1": pkg('pkg_pretend() { eerror "no kernel option"; die "pretend failed p"; }\n' + INST),
     "dev-libs/q-1": pkg('pkg_pretend() { die "pretend failed q"; }\n' + INST)}
merge_case("pretend_fail", [["dev-libs/a", "dev-libs/p", "dev-libs/q", "--color=n"], state], e)
merge_case("pretend_fail_keepgoing", [["dev-libs/a", "dev-libs/p", "dev-libs/q", "--color=n", "--keep-going"], state], e)
# Manifest of a later package is wrong: thick manifests
_w = merge._write
merge._write = lambda p, t: _w(p, t.replace("thin-manifests = true", "thin-manifests = false"))
def manifests(root):
    import hashlib
    repo = side(root) + "/repo/dev-libs/"
    for pn in ("a", "m"):
        data = open(f"{repo}{pn}/{pn}-1.ebuild", "rb").read()
        open(f"{repo}{pn}/Manifest", "w").write(f"EBUILD {pn}-1.ebuild {len(data)} BLAKE2B {hashlib.blake2b(data).hexdigest()} SHA512 {hashlib.sha512(data).hexdigest()}\n")
    open(f"{repo}m/m-1.ebuild", "a").write("# tampered\n")
e = {"dev-libs/a-1": pkg(INST), "dev-libs/m-1": pkg(INST)}
merge_case("manifest_later", [manifests, ["dev-libs/a", "dev-libs/m", "--color=n"], state], e)
merge._write = _w
# failures outside the build: preinst and postinst die
e = {"dev-libs/a-1": pkg(INST), "dev-libs/pre-1": pkg('pkg_preinst() { die pre; }\n' + INST),
     "dev-libs/post-1": pkg('pkg_postinst() { die post; }\n' + INST), "dev-libs/z-1": pkg(INST)}
merge_case("preinst_die", [["dev-libs/pre", "dev-libs/z", "--color=n"], state], e)
merge_case("postinst_die", [["dev-libs/post", "dev-libs/z", "--color=n"], state], e)
e = {"dev-libs/a-1": pkg(INST)}
merge_case("digest_feature", [["dev-libs/a", "--color=n"], state, cat()], e, make_conf='FEATURES="${FEATURES} digest"\n')
merge_case("tmpdir_room", [["dev-libs/a", "--color=n", "--jobs=2", "--jobs-tmpdir-require-free-gb=1000000"], state], e)
