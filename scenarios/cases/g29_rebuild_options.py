import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# The changed-deps report, the rebuild options on a masked installed version and with binaries,
# and a held update. Portage ignores --solver, so only Portuale's line differs between the pairs.
E = {"EAPI": "8"}
W = ["dev-libs/a"]
UD = {"--update": True, "--deep": True}
D = {"--deep": True}
SOLVERS = [{}, {"--solver": "pubgrub"}]


def x(**kw):
    return dict(E, RDEPEND="dev-libs/y", **kw)


def tree(mask_keyword=False):
    return {"dev-libs/x-1": x(KEYWORDS="~x86") if mask_keyword else x(), "dev-libs/y-1": E,
            "dev-libs/a-1": dict(E, RDEPEND="dev-libs/x")}


def pkg(changed):
    """x-1 with the change; "repository" is written as cpv::repo."""
    changed = dict(changed)
    repo = changed.pop("repository", None)
    return {"dev-libs/x-1" + ("::" + repo if repo else ""): dict(x(), **changed)}


def installed(**changed):
    return {**pkg(changed), "dev-libs/y-1": E, "dev-libs/a-1": dict(E, RDEPEND="dev-libs/x")}


def both_ways(args, options):
    return [(args, dict(options, **s)) for s in SOLVERS]


print("##### report")
case(ebuilds=tree(), installed=installed(RDEPEND=""), world=W,
     runs=both_ways(["@world"], dict(UD, **{"--changed-deps-report": "y"}))
     + both_ways(["@world"], dict(UD, **{"--changed-deps-report": "y", "--dynamic-deps": "n"})))

CHANGED = [("--changed-deps", {"RDEPEND": ""}), ("--changed-slot", {"SLOT": "0/old"}),
           ("--newrepo", {"repository": "other"})]
# The playground skips main.py, so each value is the one main.py would store: create_depgraph_params
# tests --changed-slot with "is True" and would ignore the string "y".
VALUE = {"--changed-deps": "y", "--changed-slot": True, "--newrepo": True}
MASKS = [("package.mask", {"profile": {"package.mask": ("=dev-libs/x-1",)}}, False), ("keyword", {}, True)]
for mask, extra, keyword in MASKS:
    for option, change in CHANGED:
        flag = {option: VALUE[option]}
        print("#####", mask, option)
        case(ebuilds=tree(keyword), installed=installed(**change), world=W,
             runs=both_ways(["@world"], dict(D, **flag)) + both_ways(["@world"], dict(UD, **flag))
             + both_ways(["dev-libs/x"], dict({"--noreplace": True}, **flag)), **extra)

for option, change in CHANGED:
    flag = {option: VALUE[option]}
    for label, bins in (("new binary", {"dev-libs/x-1": x()}), ("old binary", pkg(change))):
        print("#####", option, "with a", label)
        case(ebuilds=tree(), installed=installed(**change), binpkgs=bins, world=W,
             runs=both_ways(["@world"], dict(UD, **flag, **{"--usepkg": True}))
             + both_ways(["@world"], dict(UD, **flag, **{"--usepkgonly": True})))

print("##### held update")
held = {"dev-libs/p-1.0": {"EAPI": "8", "SLOT": "1"}, "dev-libs/p-1.1": {"EAPI": "8", "SLOT": "1"},
        "dev-libs/h-1": dict(E, RDEPEND="=dev-libs/p-1.0"), "dev-libs/a-1": E,
        "dev-libs/a-2": dict(E, RDEPEND=">=dev-libs/p-1.1:1")}
case(ebuilds=held, installed={k: held[k] for k in ("dev-libs/p-1.0", "dev-libs/h-1", "dev-libs/a-1")},
     world=["dev-libs/h", "dev-libs/a"],
     runs=both_ways(["@world"], {"--update": True}) + both_ways(["@world"], UD)
     + both_ways(["@world"], dict(UD, **{"--quiet": True})))
