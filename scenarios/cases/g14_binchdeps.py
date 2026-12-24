import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# binary with stale dependencies: is the user told why it was ignored?
eb = {"dev-libs/a-1": {"EAPI": "8", "RDEPEND": "dev-libs/b"}, "dev-libs/b-1": {"EAPI": "8"}}
for label, bdeps in (("stale deps", ""), ("control same deps", "dev-libs/b")):
    print("#####", label)
    case(runs=[(["dev-libs/a"], {"--usepkg": True}), (["dev-libs/a"], {"--usepkg": True, "--binpkg-changed-deps": "n"})],
         ebuilds=eb, binpkgs={"dev-libs/a-1": {"EAPI": "8", "RDEPEND": bdeps}})
