import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
def go(title, ebuild, opts, inst={}):
    print("#####", title)
    case(runs=[(["dev-libs/a"], opts)], ebuilds={"dev-libs/a-1": ebuild, "dev-libs/t-1": {"EAPI": "8"}, "dev-libs/r-1": {"EAPI": "8"}}, installed=inst)
go("eapi5 rdeps", {"EAPI": "5", "DEPEND": "dev-libs/t", "RDEPEND": "dev-libs/r"}, {"--root-deps": "rdeps"})
go("eapi7 rdeps", {"EAPI": "7", "DEPEND": "dev-libs/t", "RDEPEND": "dev-libs/r"}, {"--root-deps": "rdeps"})
go("buildpkgonly", {"EAPI": "8", "BDEPEND": "dev-libs/t", "RDEPEND": "dev-libs/r"}, {"--buildpkgonly": True})
go("buildpkgonly deep", {"EAPI": "8", "BDEPEND": "dev-libs/t", "RDEPEND": "dev-libs/r"}, {"--buildpkgonly": True, "--deep": True})
go("onlydeps ideps", {"EAPI": "8", "IDEPEND": "dev-libs/t", "RDEPEND": "dev-libs/r"}, {"--onlydeps": True, "--onlydeps-with-rdeps": "n"})
go("onlydeps rdeps=n ideps=y", {"EAPI": "8", "IDEPEND": "dev-libs/t", "RDEPEND": "dev-libs/r"}, {"--onlydeps": True, "--onlydeps-with-rdeps": "n", "--onlydeps-with-ideps": "y"})
go("nodeps blocker", {"EAPI": "8", "RDEPEND": "!dev-libs/r"}, {"--nodeps": True}, inst={"dev-libs/r-1": {"EAPI": "8"}})
go("onlydeps blocker", {"EAPI": "8", "RDEPEND": "!dev-libs/r dev-libs/t"}, {"--onlydeps": True}, inst={"dev-libs/r-1": {"EAPI": "8"}})
