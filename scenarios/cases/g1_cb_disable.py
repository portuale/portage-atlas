import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# The only cycle solution turns a flag off, which switches to another dependency.
eb = {"dev-libs/a-1": {"EAPI": "8", "IUSE": "foo", "DEPEND": "foo? ( dev-libs/b ) !foo? ( dev-libs/c )"},
      "dev-libs/b-1": {"EAPI": "8", "DEPEND": "dev-libs/a"},
      "dev-libs/c-1": {"EAPI": "8"}}
conf = {"make.conf": ('USE="foo"',)}
print("######## c already installed")
case(runs=[(["dev-libs/a"], {"--cycle-break": "y"})], ebuilds=eb, installed={"dev-libs/c-1": {"EAPI": "8"}}, user_config=conf)
print("######## c not installed")
case(runs=[(["dev-libs/a"], {"--cycle-break": "y"})], ebuilds=eb, user_config=conf)
print("######## control: no !foo? branch")
eb2 = dict(eb); eb2["dev-libs/a-1"] = {"EAPI": "8", "IUSE": "foo", "DEPEND": "foo? ( dev-libs/b )"}
case(runs=[(["dev-libs/a"], {"--cycle-break": "y"})], ebuilds=eb2, user_config=conf)
