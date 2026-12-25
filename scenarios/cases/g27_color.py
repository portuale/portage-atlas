import sys; sys.path.insert(0, "scenarios"); from merge import *

eb = {f"dev-libs/{n}-{v}": {} for n in ("w", "s", "p", "o") for v in (1, 2)}
eb.update({"dev-libs/d-1": {"RDEPEND": "dev-libs/w"}})
cfg = {"profile/packages": "*dev-libs/s\n"}
pre = [["=dev-libs/w-1", "=dev-libs/s-1", "--color=n", "-q"], ["=dev-libs/p-1", "--oneshot", "--color=n", "-q"]]
for extra in (["-pv"], ["-pv", "--tree"], ["-pv", "--oneshot"]):
    merge_case("world/system colours " + " ".join(extra), [*pre, ["dev-libs/w", "dev-libs/s", "dev-libs/p", "dev-libs/o", "--color=y", *extra]], eb, config=cfg)
merge_case("tree nomerge colours", [["dev-libs/w", "--color=n", "-q"], ["dev-libs/d", "dev-libs/w", "--color=y", "-pv", "--tree", "--onlydeps"]], eb, config=cfg)
merge_case("system root tree", [*pre, ["@world", "--color=y", "-puDv", "--tree"]], eb, config=cfg)
