import sys; from g23_lib import *
B = ["--color=n"]
merge_case("upgrade candidate fails in depend phase", [["=dev-libs/a-1", *B], ["-u", "dev-libs/a", *B], ["-pu", "@world", *B]],
    {"dev-libs/a-1": {}, "dev-libs/a-2": {"BODY": "inherit nosuch"}})
merge_case("dependency fails in depend phase", [["dev-libs/b", *B]], {"dev-libs/a-1": {"BODY": 'die "boom global"'}, "dev-libs/b-1": {"RDEPEND": "dev-libs/a"}})
