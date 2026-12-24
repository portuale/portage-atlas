import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
def run(pslot, extra={}):
    case(ebuilds={"app-misc/p-1": {"EAPI": "8", "SLOT": pslot, "DEPEND": "dev-libs/l:=", "RDEPEND": "dev-libs/l:="},
                  "dev-libs/l-2": {"EAPI": "8", "SLOT": "0/2"}, **extra},
         installed={"app-misc/p-1": {"EAPI": "8", "SLOT": "1", "DEPEND": "dev-libs/l:0/1=", "RDEPEND": "dev-libs/l:0/1="},
                    "dev-libs/l-2": {"EAPI": "8", "SLOT": "0/2"}},
         world=["app-misc/p"], runs=[(["@world"], {"--update": True, "--deep": True}), (["dev-libs/l"], {"--oneshot": True})])
print("###### same version moved from SLOT 1 to SLOT 2"); run("2")
print("###### control: SLOT unchanged"); run("1")
print("###### moved, plus an older version still in SLOT 1"); run("2", {"app-misc/p-0": {"EAPI": "8", "SLOT": "1", "RDEPEND": "dev-libs/l:=", "DEPEND": "dev-libs/l:="}})
