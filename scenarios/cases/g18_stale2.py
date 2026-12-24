import sys, os; from g18_lib import *
def noisy(root): open(root + "/noisy", "w").close()
def quiet(root): os.unlink(root + "/noisy")
e = {"dev-libs/a-1": p('pkg_postrm() { if [[ -e ${ROOT}/noisy ]]; then ewarn msg-from-first-time; die boom; fi; }')}
merge_case("elog-stale-after-die", [noisy, I("=dev-libs/a-1"), I("-C", "dev-libs/a"), quiet, I("=dev-libs/a-1"), I("-C", "dev-libs/a")], e)
merge_case("elog-stale-after-die-control", [I("=dev-libs/a-1"), I("-C", "dev-libs/a")], e)
