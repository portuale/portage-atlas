import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# Plain `emerge a --rebuild-if-*`: is the installed reverse build dependency rebuilt?
d = {"EAPI": "8", "DEPEND": "dev-libs/a", "RDEPEND": "dev-libs/a"}
eb = {"dev-libs/a-1": {"EAPI": "8"}, "dev-libs/a-2": {"EAPI": "8"}, "dev-libs/b-1": d}
case(runs=[(["dev-libs/a"], {"--rebuild-if-unbuilt": True}),
           (["dev-libs/a"], {"--rebuild-if-new-ver": True}),
           (["dev-libs/a"], {"--rebuild-if-new-rev": True, "--update": True}),
           (["dev-libs/a"], {"--rebuild-if-unbuilt": True, "--update": True, "--deep": True}),
           (["@world"], {"--rebuild-if-unbuilt": True, "--update": True, "--deep": True})],
     ebuilds=eb, installed={"dev-libs/a-1": {"EAPI": "8"}, "dev-libs/b-1": d}, world=["dev-libs/b"])
