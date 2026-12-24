import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
merge_case("malformed updates line", [["dev-libs/g20oth", C], write("profiles/updates/1Q-2026", "move dev-libs/a\nrename dev-libs/a dev-libs/b\nslotmove dev-libs/a 0 1/2\n", repo=True),
    ["--oneshot", "dev-libs/g20oth", C]], {"dev-libs/g20oth-1": pkg()})
