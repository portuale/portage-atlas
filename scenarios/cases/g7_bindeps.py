import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# binary package with an unsatisfiable build-time dep / build-time blocker
b = {"EAPI": "8", "DEPEND": "dev-libs/nope"}
case(runs=[(["dev-libs/b"], {"--usepkg": True, "--with-bdeps": "y"}),
           (["dev-libs/b"], {"--usepkg": True}),
           (["dev-libs/b"], {"--usepkgonly": True, "--with-bdeps": "y"})],
     ebuilds={"dev-libs/b-1": dict(b)}, binpkgs={"dev-libs/b-1": dict(b)})
c = {"EAPI": "8", "DEPEND": "!dev-libs/x"}
case(runs=[(["dev-libs/c"], {"--usepkg": True, "--with-bdeps": "y"})],
     ebuilds={"dev-libs/c-1": dict(c), "dev-libs/x-1": {"EAPI": "8"}}, binpkgs={"dev-libs/c-1": dict(c)},
     installed={"dev-libs/x-1": {"EAPI": "8"}}, world=["dev-libs/x"])
