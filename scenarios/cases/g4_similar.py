import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
def eb(anyof):
    return {"dev-libs/p-2": {"EAPI": "8", "DEPEND": "dev-libs/missing"},
            "dev-libs/p-1": {"EAPI": "8", "DEPEND": anyof},
            "dev-libs/x-1": {"EAPI": "8"}, "dev-libs/y-1": {"EAPI": "8"}}
print("##### older p has || ( ( x missing ) y )")
case(ebuilds=eb("|| ( ( dev-libs/x dev-libs/missing ) dev-libs/y )"), runs=[(["dev-libs/p"], {})])
print("##### control: || ( y ( x missing ) )")
case(ebuilds=eb("|| ( dev-libs/y ( dev-libs/x dev-libs/missing ) )"), runs=[(["dev-libs/p"], {})])
