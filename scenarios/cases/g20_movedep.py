import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
# control for "move onto an installed cpv": no updates file, the dependency is simply satisfied
E2 = {"dev-libs/g20da-1": pkg(), "dev-libs/g20db-1": pkg(), "dev-libs/g20dc-1": pkg("dev-libs/g20db")}
merge_case("control: depclean -p without a move", [["--nodeps", "dev-libs/g20da", "dev-libs/g20db", "dev-libs/g20dc", C], ["--depclean", "-p", C]], E2)
