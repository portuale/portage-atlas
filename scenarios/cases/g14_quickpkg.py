import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
import both
# --quickpkg-direct with a separate target ROOT: a build dependency must still go to the running root
record = both._portuale
both._portuale = lambda p, args: record(p, args, root=p.target_root)
e = lambda **k: {"EAPI": "8", **k}
for label, o in (("quickpkg-direct", {"--usepkg": True, "--quickpkg-direct": "y"}), ("control without", {"--usepkg": True})):
    print("#####", label)
    case(runs=[(["dev-libs/a"], o)], targetroot=True,
         ebuilds={"dev-libs/a-1": e(BDEPEND="dev-libs/t"), "dev-libs/t-1": e()})
