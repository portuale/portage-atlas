"""Who else can read a build directory: the modes a phase sees."""
import sys; sys.path.insert(0, "scenarios"); from merge import *

BODY = 'S="${WORKDIR}"\nsrc_compile() { echo "modes $(stat -c %a "${PORTAGE_BUILDDIR}") $(stat -c %a "${WORKDIR}")"; }'
merge_case("build directory modes", [["=dev-libs/a-1", "--color=n", "--quiet-build=n"]], {"dev-libs/a-1": {"BODY": BODY}})
