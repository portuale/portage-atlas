import sys, os; from g18_lib import *
def stamp(s):
    def f(root): open(root + "/stamp", "w").write(s)
    f.__name__ = "stamp " + s
    return f
def no_env(root): os.unlink(root + "/var/db/pkg/dev-libs/a-1/environment.bz2")
# STAMP is fixed at install time and saved in environment.bz2
e = {"dev-libs/a-1": p('pkg_setup() { STAMP=$(cat "${ROOT}/stamp"); }\npkg_prerm() { echo "prerm STAMP=${STAMP:-none}" > "${ROOT}/prerm-ran"; [[ ${STAMP} != first ]] || die boom; }')}
merge_case("stale-env", [stamp("first"), I("=dev-libs/a-1"), I("-C", "dev-libs/a"), stamp("second"), I("=dev-libs/a-1"), no_env, I("-C", "dev-libs/a")], e, show=["/prerm-ran"])
merge_case("stale-env-control", [stamp("second"), I("=dev-libs/a-1"), no_env, I("-C", "dev-libs/a")], e, show=["/prerm-ran"])
