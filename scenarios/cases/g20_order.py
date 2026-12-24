import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
W = "var/lib/portage/world"
def run(label, files):
    E = {f"dev-libs/{n}-1": pkg() for n in "a b c oth".split()}
    merge_case(label, [["dev-libs/a", C]] + [write("profiles/updates/" + n, t, repo=True) for n, t in files]
        + [["--oneshot", "dev-libs/oth", C], cat("/" + W), ["--oneshot", "dev-libs/oth", C], cat("/" + W), vdb], E)
AB, BC = "move dev-libs/a dev-libs/b\n", "move dev-libs/b dev-libs/c\n"
run("chain a->b in 2Q-2024, b->c in 1Q-2026", [("2Q-2024", AB), ("1Q-2026", BC)])
run("control: chain a->b in 1Q-2025, b->c in 2Q-2025", [("1Q-2025", AB), ("2Q-2025", BC)])
