"""Rebuild of the same version with another USE flag: what pkg_postinst sees and what is recorded."""
import sys, os, bz2, glob; sys.path.insert(0, "scenarios"); from merge import *
B = r'''
S="${WORKDIR}"
src_install() { dodir /usr/share/a; }
pkg_postinst() { echo "postinst USE_foo=$(usex foo on off)" >> "${EROOT}/log"; }
pkg_prerm() { :; }
'''
ROOTS = []
def use(flags):
    def f(root):
        open(os.path.dirname(root) + "/conf/etc/portage/package.use", "w").write(f"dev-libs/a {flags}\n")
    f.__name__ = "use_" + flags.replace("-", "no")
    return f
def vdb_env(root):
    for p in glob.glob(root + "/var/db/pkg/dev-libs/a-1/environment.bz2"):
        e = bz2.decompress(open(p, "rb").read()).decode()
        print(root.split("merge-")[1].split("-")[0], "vdb USE line:", [l for l in e.splitlines() if l.startswith("declare -x USE=")],
              "USE file:", open(os.path.dirname(p) + "/USE").read().split())
E = ["=dev-libs/a-1", "--color=n"]
for eapi in ("7", "8"):
    merge_case(f"USE change rebuild EAPI {eapi}", [use("-foo"), E, vdb_env, use("foo"), E, vdb_env],
               {"dev-libs/a-1": {"EAPI": eapi, "IUSE": "foo", "BODY": B}}, config={"package.use": ""}, show=["/log"])
# Control: the same change with a new version, so that the two build directories differ.
merge_case("control upgrade", [use("-foo"), E, use("foo"), ["=dev-libs/a-2", "--color=n"], vdb_env],
           {"dev-libs/a-1": {"IUSE": "foo", "BODY": B}, "dev-libs/a-2": {"IUSE": "foo", "BODY": B}}, config={"package.use": ""}, show=["/log"])
merge_case("binary reinstall: use-off package over use-on", [use("-foo"), [*E, "--buildpkgonly"], use("foo"), E,
           use("-foo"), ["dev-libs/a", "--usepkgonly", "--color=n"], vdb_env],
           {"dev-libs/a-1": {"IUSE": "foo", "BODY": B}}, config={"package.use": ""}, show=["/log"])
