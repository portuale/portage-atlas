import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
for name, meta in (("noslot", {"SLOT": ""}), ("baddep", {"RDEPEND": "( dev-libs/x"}),
                   ("badlic", {"LICENSE": "|| GPL-2"}), ("badrequse", {"EAPI": "8", "IUSE": "f", "REQUIRED_USE": "|| ("})):
    print("#####", name)
    case([(["dev-libs/a"], {}), (["dev-libs/b"], {})],
         ebuilds={"dev-libs/a-1": {"EAPI": "8"}, "dev-libs/a-2": {"EAPI": "8", **meta},
                  "dev-libs/b-1": {"EAPI": "8", "RDEPEND": ">=dev-libs/a-2"}, "dev-libs/x-1": {}})
