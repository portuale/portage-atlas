import sys, os; sys.path.insert(0, "scenarios"); from merge import *
I = lambda *a: [*a, "--color=n"]
def p(body): return {"BODY": "S=\"${WORKDIR}\"\nsrc_install() { insinto /usr/share/g; echo x > f; doins f; }\n" + body}
def stamp(s):
    def f(root): open(root + "/stamp", "w").write(s)
    f.__name__ = "stamp " + s
    return f
def no_env(root): os.unlink(root + "/var/db/pkg/dev-libs/g18stale-1/environment.bz2")
# STAMP is fixed at install time and saved in environment.bz2
e = {"dev-libs/g18stale-1": p('pkg_setup() { STAMP=$(cat "${ROOT}/stamp"); }\npkg_prerm() { echo "prerm STAMP=${STAMP:-none}" > "${ROOT}/prerm-ran"; [[ ${STAMP} != first ]] || die boom; }')}
merge_case("stale-env", [stamp("first"), I("=dev-libs/g18stale-1"), I("-C", "dev-libs/g18stale"), stamp("second"), I("=dev-libs/g18stale-1"), no_env, I("-C", "dev-libs/g18stale")], e, show=["/prerm-ran"])
merge_case("stale-env-control", [stamp("second"), I("=dev-libs/g18stale-1"), no_env, I("-C", "dev-libs/g18stale")], e, show=["/prerm-ran"])
# Both cases use the bed as is: PORTAGE_TMPDIR comes from make.conf only.
