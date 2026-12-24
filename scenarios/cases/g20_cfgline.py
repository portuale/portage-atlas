import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
def cat(root):
    p = root + "/etc/portage/._cfg0000_package.use"
    print("---", root.split("merge-")[1][:8], repr(open(p).read()) if os.path.exists(p) else "(no ._cfg)")
for line in ["dev-libs/old::test b", "dev-libs/old a"]:
    E = {"dev-libs/old-1": pkg(), "dev-libs/new-1": pkg(), "dev-libs/oth-1": pkg()}
    merge_case("cfgline " + line, [["--nodeps", "dev-libs/old", C],
        write("etc/portage/package.use", line + "\n"),
        write("profiles/updates/4Q-2026", "move dev-libs/old dev-libs/new\n", repo=True),
        ["--oneshot", "dev-libs/oth", C], cat], E)
