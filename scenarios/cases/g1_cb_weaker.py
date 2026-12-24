import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# Breaking needs a flag turned on; that also weakens x[!minimal?] to plain x.
eb = {"dev-libs/a-1": {"EAPI": "8", "IUSE": "minimal", "DEPEND": "!minimal? ( dev-libs/b ) dev-libs/x[!minimal?]"},
      "dev-libs/b-1": {"EAPI": "8", "DEPEND": "dev-libs/a"},
      "dev-libs/x-1": {"EAPI": "8", "IUSE": "minimal"}}
inst = {"dev-libs/x-1": {"EAPI": "8", "IUSE": "minimal"}}
conf = {"make.conf": ('USE="-minimal"',)}
case(runs=[(["dev-libs/a"], {"--cycle-break": "y"})], ebuilds=eb, installed=inst, user_config=conf)
print("######## control: plain x")
eb2 = dict(eb); eb2["dev-libs/a-1"] = {"EAPI": "8", "IUSE": "minimal", "DEPEND": "!minimal? ( dev-libs/b ) dev-libs/x"}
case(runs=[(["dev-libs/a"], {"--cycle-break": "y"})], ebuilds=eb2, installed=inst, user_config=conf)
