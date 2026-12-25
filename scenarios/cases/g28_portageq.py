import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g28_lib import *
body = 'S="${WORKDIR}"\nsrc_install() { insinto /etc; echo u > u; doins u; insinto /usr/share/a; doins u; }'
E = {"dev-libs/a-1": {"BODY": body, "IUSE": "foo", "LICENSE": "X", "SLOT": "0/1"}, "dev-libs/a-2": {"KEYWORDS": "~x86"},
     "app-misc/b-1": {}, "app-misc/b-2": {"KEYWORDS": ""}}
def Q(*a):
    return ["portageq", *a]
def IN(text, *a):
    return ["IN", text, "portageq", *a]
merge_case("installed queries", [["=dev-libs/a-1", C],
    Q("best_visible", "ROOT", "a"), Q("best_visible", "ROOT", "dev-libs/a"), Q("best_visible", "ROOT", "installed", "a"),
    Q("best_visible", "ROOT", "dev-libs/a::test"), Q("best_visible", "ROOT", "ebuild", "dev-libs/nothere"),
    Q("mass_best_visible", "ROOT", "a", "dev-libs/a"),
    Q("match", "ROOT", "a"), Q("match", "ROOT", ""), Q("match", "ROOT", "dev-libs/*"), Q("match", "ROOT", "*/*::test"),
    Q("has_version", "ROOT", "a"), Q("best_version", "ROOT", "a"), Q("has_version", "ROOT", "dev-libs/a::other"),
    Q("is_protected", "ROOT", "ROOT/etc/u"), Q("is_protected", "ROOT", "/etc/u"), Q("is_protected", "ROOT/", "ROOT/etc/u"),
    IN("ROOT/etc/u\nROOT/usr/share/a/u\nrel\n", "filter_protected", "ROOT"),
    Q("owners", "ROOT", "ROOT/etc/u", "u", "nothere"), Q("contents", "ROOT", "dev-libs/a-1"), Q("contents", "ROOT", "dev-libs/a"),
    Q("license_path", "ROOT", "test", "X"), Q("license_path", "ROOT", "test", "nothere"), Q("license_path", "ROOT", "nope", "X"),
    Q("metadata", "ROOT", "installed", "dev-libs/a-1", "SLOT", "USE"),
    ], E, show=[])
merge_case("pquery", [
    Q("pquery"), Q("pquery", "a"), Q("pquery", "--no-filters", "dev-libs/a"), Q("pquery", "-n"), Q("pquery", "--no-filters", "-n", "*/*"),
    Q("pquery", ">=dev-libs/a-1"), Q("pquery", "dev-libs/a:0"), Q("pquery", "dev-libs/a:0/1"), Q("pquery", "dev-libs/a[foo]"),
    Q("pquery", "--repo", "test", "b"), Q("pquery", "--repo", "nope", "b"), Q("pquery", "--orphaned"), Q("pquery", "-nq"),
    Q("pquery", "--no-filters", "--maintainer-email=x@y.z"), Q("pquery", "--help"),
    Q("dev-libs/a"), Q("a"), Q("--version"), Q("--help"), Q(), Q("nonsense"),
    ], E)
