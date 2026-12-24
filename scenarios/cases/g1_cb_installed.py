import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# The transient build of a needs installed x, whose RDEPEND b is being upgraded (and b needs a).
eb = {"dev-libs/a-1": {"EAPI": "8", "IUSE": "foo", "DEPEND": "foo? ( >=dev-libs/b-2 ) dev-libs/x"},
      "dev-libs/b-1": {"EAPI": "8"},
      "dev-libs/b-2": {"EAPI": "8", "DEPEND": "dev-libs/a"},
      "dev-libs/x-1": {"EAPI": "8", "RDEPEND": "dev-libs/b"}}
conf = {"make.conf": ('USE="foo"',)}
inst = {"dev-libs/b-1": {"EAPI": "8"}, "dev-libs/x-1": {"EAPI": "8", "RDEPEND": "dev-libs/b"}}
for opts in ({"--cycle-break": "y"}, {"--cycle-break": "y", "--deep": True, "--update": True}):
    case(runs=[(["dev-libs/a"], opts)], ebuilds=eb, installed=inst, user_config=conf, world=["dev-libs/x"])
print("######## control: x not used by a")
eb2 = dict(eb); eb2["dev-libs/a-1"] = {"EAPI": "8", "IUSE": "foo", "DEPEND": "foo? ( >=dev-libs/b-2 )"}
case(runs=[(["dev-libs/a"], {"--cycle-break": "y"})], ebuilds=eb2, installed=inst, user_config=conf, world=["dev-libs/x"])
