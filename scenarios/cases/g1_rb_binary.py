import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# b has a binary package and build-depends on a, which is built from source in this run.
b = {"EAPI": "8", "DEPEND": "dev-libs/a", "RDEPEND": "dev-libs/a"}
case(runs=[(["dev-libs/b"], {"--usepkg": True, "--rebuild-if-unbuilt": True}),
           (["dev-libs/b"], {"--usepkg": True})],
     ebuilds={"dev-libs/a-1": {"EAPI": "8"}, "dev-libs/b-1": b}, binpkgs={"dev-libs/b-1": dict(b)})
