import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
def remove_repo(root):
    import shutil
    shutil.rmtree(os.path.dirname(root) + "/repo/dev-libs/g20da")
for label, inst in [("plain move, consumer ebuild still names the old package", ["dev-libs/g20da", "dev-libs/g20dc"]),
                    ("move onto an installed cpv", ["dev-libs/g20da", "dev-libs/g20db", "dev-libs/g20dc"])]:
    E = {"dev-libs/g20da-1": pkg(), "dev-libs/g20db-1": pkg(), "dev-libs/g20dc-1": pkg("dev-libs/g20da"), "dev-libs/g20oth-1": pkg()}
    merge_case(label, [["--nodeps", *inst, C],
        write("profiles/updates/4Q-2026", "move dev-libs/g20da dev-libs/g20db\n", repo=True),
        remove_repo, ["--oneshot", "--nodeps", "dev-libs/g20oth", C], ["--depclean", "-p", C], ["--depclean", "-p", "--dynamic-deps=n", C], ["-puD", "@world", C]], E)
E = {"dev-libs/g20da-1": pkg(), "dev-libs/g20db-1": pkg(), "dev-libs/g20oth-1": pkg()}
merge_case("move onto an installed cpv: can the old entry be removed?", [["--nodeps", "dev-libs/g20da", "dev-libs/g20db", C],
    write("profiles/updates/4Q-2026", "move dev-libs/g20da dev-libs/g20db\n", repo=True),
    ["--oneshot", "--nodeps", "dev-libs/g20oth", C], ["--unmerge", "dev-libs/g20da", C], vdb, ["--unmerge", "=dev-libs/g20db-1", C], vdb], E)
