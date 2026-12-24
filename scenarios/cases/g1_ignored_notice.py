import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# Is the user told that a binary was ignored for its USE? (incidental to pair 1.4)
b = {"EAPI": "8", "IUSE": "foo"}
case(runs=[(["dev-libs/b"], {"--usepkg": True})], ebuilds={"dev-libs/b-1": b},
     binpkgs={"dev-libs/b-1": dict(b, USE="foo")})
