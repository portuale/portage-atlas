import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# The binary of b has USE=foo, which only an autounmask USE change would request.
b = {"EAPI": "8", "IUSE": "foo"}
case(runs=[(["dev-libs/a"], {"--usepkg": True}),
           (["dev-libs/a"], {"--usepkg": True, "--backtrack": 0})],
     ebuilds={"dev-libs/a-1": {"EAPI": "8", "RDEPEND": "dev-libs/b[foo]"}, "dev-libs/b-1": b},
     binpkgs={"dev-libs/b-1": dict(b, USE="foo")})
