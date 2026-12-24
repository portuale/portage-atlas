import sys; sys.path.insert(0, "scenarios"); from merge import *

TRACE = r'''S="${WORKDIR}"
IUSE="test"
t() { echo "@@ ${PF} ${EBUILD_PHASE}/${EBUILD_PHASE_FUNC} MT=${MERGE_TYPE} RV=[${REPLACING_VERSIONS}] RB=[${REPLACED_BY_VERSION}] pwd=${PWD##*/} um=$(umask)"; }
pkg_pretend() { t; }
pkg_setup() { t; }
src_unpack() { t; }
src_prepare() { t; default; }
src_configure() { t; }
src_compile() { t; }
src_test() { t; }
src_install() { t; echo x > x; insinto /usr/share/${PN}; doins x; }
pkg_preinst() { t; }
pkg_postinst() { t; }
pkg_prerm() { t; }
pkg_postrm() { t; }
pkg_info() { t; }
pkg_config() { t; }'''
ebs = {"dev-libs/a-1": {"BODY": TRACE}, "dev-libs/a-2": {"BODY": TRACE}}
B = ["--color=n", "--quiet-build=n"]
def grep(out):
    return [l for l in out.split("\n") if l.startswith("@@") or "rror" in l]
import merge as M
orig = M.Side.run
def run(self, argv):
    rc, out = orig(self, argv)
    return rc, "\n".join(grep(out)) if "@@" in out else out
M.Side.run = run
which = sys.argv[1:] or ["src", "bin", "test", "eb"]
if "src" in which:
    merge_case("order: build, reinstall, upgrade, unmerge", [["=dev-libs/a-1", *B], ["=dev-libs/a-1", *B], ["=dev-libs/a-2", *B], ["--config", "=dev-libs/a-2", "--color=n"], ["--info", "dev-libs/a", "--color=n"], ["--unmerge", "dev-libs/a", *B]], ebs)
if "bin" in which:
    merge_case("order: buildpkg, buildpkgonly, binary merge", [["=dev-libs/a-1", "-B", *B], ["=dev-libs/a-1", "-K", *B], ["=dev-libs/a-2", "-b", *B], ["=dev-libs/a-1", "-K", *B]], ebs)
if "test" in which:
    merge_case("order: FEATURES=test", [["=dev-libs/a-1", *B]], ebs, make_conf='FEATURES="${FEATURES} test"\n')
if "eb" in which:
    E = "%s/dev-libs/a/a-1.ebuild"
    # ebuild(1) needs the path inside each side's repo
    orig2 = M.Side.run
    def run2(self, argv):
        return orig2(self, [a.replace("REPO", self.repo) for a in argv])
    M.Side.run = run2
    P = "REPO/dev-libs/a/a-1.ebuild"
    merge_case("order: ebuild phases and stamps", [["ebuild", P, "manifest"], ["ebuild", P, "compile"], ["ebuild", P, "compile"], ["ebuild", P, "install"], ["ebuild", P, "qmerge"], ["ebuild", P, "install"], ["ebuild", P, "merge"], ["ebuild", P, "unmerge"], ["ebuild", P, "clean", "test"], ["ebuild", P, "setup"], ["ebuild", P, "info"], ["ebuild", P, "config"], ["ebuild", P, "pretend"]], ebs)
