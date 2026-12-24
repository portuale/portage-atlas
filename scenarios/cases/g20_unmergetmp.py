import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
body = 'S="${WORKDIR}"\nsrc_install() { insinto /x; echo a > f; doins f; }\npkg_prerm() { echo "T=${T##*/portage/} base=${PORTAGE_BUILDDIR}" > "${EROOT}/prerm"; }'
merge_case("unmerge builddir", [["dev-libs/g20uniq", C], ["--unmerge", "dev-libs/g20uniq", C], cat("/prerm")], {"dev-libs/g20uniq-1": pkg(body=body)}, show=["/prerm"])
