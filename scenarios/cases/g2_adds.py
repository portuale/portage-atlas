import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
def eb(acurl):
    return {"dev-libs/a-1": {"EAPI": "8", "IUSE": "+x", "DEPEND": acurl}, "dev-libs/b-1": {"EAPI": "8", "DEPEND": "dev-libs/a"},
            "dev-libs/c-1": {"EAPI": "8"}}
print("###### disabling x adds a dependency")
case(ebuilds=eb("x? ( dev-libs/b ) !x? ( dev-libs/c )"), runs=[(["dev-libs/a"], {"--cycle-break": "y"})])
print("###### control: disabling x adds nothing")
case(ebuilds=eb("x? ( dev-libs/b )"), runs=[(["dev-libs/a"], {"--cycle-break": "y"})])
print("###### disabling x adds a USE dependency (x=)")
e = eb("x? ( dev-libs/b ) dev-libs/c[y(-)?]")
e = eb("x? ( dev-libs/b ) dev-libs/c[y=]")
e["dev-libs/a-1"].update(IUSE="+x y", DEPEND="x? ( dev-libs/b ) dev-libs/c[!x?]")
e["dev-libs/c-1"]["IUSE"] = "x"
case(ebuilds=e, runs=[(["dev-libs/a"], {"--cycle-break": "y"})])
