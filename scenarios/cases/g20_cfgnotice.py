import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
E = {"dev-libs/a-1": pkg(), "dev-libs/oth-1": pkg()}
merge_case("notice after merge with pending cfg", [["dev-libs/a", C],
    write("etc/a.conf", "mine\n"),
    ["dev-libs/a", C],
    ["--oneshot", "dev-libs/oth", C]], E)
