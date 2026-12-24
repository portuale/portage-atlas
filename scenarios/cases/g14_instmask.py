import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# installed package now masked by license / keyword / package.mask
for label, extra, uc in (("license", {"LICENSE": "EULA"}, {"make.conf": ('ACCEPT_LICENSE="* -EULA"',)}),
                         ("keyword -*", {"KEYWORDS": "-*"}, {}),
                         ("control package.mask", {}, {"package.mask": ("dev-libs/a",)})):
    print("#####", label)
    eb = {"dev-libs/a-1": {"EAPI": "8", **extra}}
    case(runs=[(["@world"], {"--update": True, "--deep": True})], ebuilds=eb, installed=eb, world=["dev-libs/a"], user_config=dict(uc))
