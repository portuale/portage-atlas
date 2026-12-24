import sys; from g23_lib import *
B = ["=dev-libs/a-1", "--color=n", "--pretend", "--verbose"]
T = 'FEATURES="${FEATURES} test"\n'
for label, extra in (("control", {}), ("RESTRICT=test", {"RESTRICT": "test"})):
    merge_case("test? deps, " + label, [B], {"dev-libs/a-1": {"IUSE": "test", "DEPEND": "test? ( dev-libs/dep )", **extra}, "dev-libs/dep-1": {}}, make_conf=T)
merge_case("REQUIRED_USE/deps unsatisfiable only for restricted test", [B], {"dev-libs/a-1": {"IUSE": "test", "RESTRICT": "test", "DEPEND": "test? ( dev-libs/nothere )"}}, make_conf=T)
