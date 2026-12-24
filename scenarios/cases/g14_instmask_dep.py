import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# installed masked package reached only as a dependency of a world package
for label, extra, uc in (("license", {"LICENSE": "EULA"}, {"make.conf": ('ACCEPT_LICENSE="* -EULA"',)}),
                         ("control package.mask", {}, {"package.mask": ("dev-libs/a",)})):
    print("#####", label)
    eb = {"dev-libs/a-1": {"EAPI": "8", **extra}, "app-misc/p-1": {"EAPI": "8", "RDEPEND": "dev-libs/a"}}
    case(runs=[(["@world"], {"--update": True, "--deep": True})], ebuilds=eb, installed=eb, world=["app-misc/p"], user_config=dict(uc))
