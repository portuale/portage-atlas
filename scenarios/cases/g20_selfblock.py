import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
E = {"dev-libs/g20sa-1": pkg(), "dev-libs/g20sb-1": pkg("!dev-libs/g20sa"), "dev-libs/g20oth-1": pkg()}
V = "/var/db/pkg/dev-libs/g20sb-1/RDEPEND"
merge_case("move creates a self-blocker", [["--nodeps", "dev-libs/g20sb", C], ["--buildpkgonly", "--nodeps", "dev-libs/g20sb", C],
    write("profiles/updates/4Q-2026", "move dev-libs/g20sa dev-libs/g20sb\n", repo=True), ["--oneshot", "dev-libs/g20oth", C], cat(V), pkgdir], E)
# destination already installed
E2 = {"dev-libs/g20da-1": pkg(), "dev-libs/g20db-1": pkg(), "dev-libs/g20dc-1": pkg("dev-libs/g20da"), "dev-libs/g20oth-1": pkg()}
merge_case("move onto an installed cpv", [["--nodeps", "dev-libs/g20da", "dev-libs/g20db", "dev-libs/g20dc", C],
    write("profiles/updates/4Q-2026", "move dev-libs/g20da dev-libs/g20db\n", repo=True), ["--oneshot", "dev-libs/g20oth", C], vdb,
    cat("/var/db/pkg/dev-libs/g20dc-1/RDEPEND", "/var/lib/portage/world"), ["--depclean", "-p", C]], E2)
