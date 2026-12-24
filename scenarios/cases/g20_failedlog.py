import sys, os, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
def lst(root):
    print("  builddir:", sorted(p.split("g20se-1/")[1] for p in glob.glob("/var/tmp/portage/dev-libs/g20se-1/*/*") + glob.glob("/var/tmp/portage/dev-libs/g20se-1/*/*/*")))
ok = 'S="${WORKDIR}"\nsrc_compile() { echo obj > "${S}/obj"; }\nsrc_install() { insinto /x; doins obj; }\npkg_prerm() { :; }'
bad = write("dev-libs/g20se/g20se-1.ebuild", 'EAPI="8"\nSLOT="0"\nKEYWORDS="x86"\nS="${WORKDIR}"\nsrc_compile() { echo obj > "${S}/obj"; }\nsrc_install() { die no; }\n', repo=True)
merge_case("failed rebuild, then unmerge: the kept build directory", [["=dev-libs/g20se-1", C], bad, ["=dev-libs/g20se-1", C], lst,
    ["--unmerge", "dev-libs/g20se", C], lst], {"dev-libs/g20se-1": pkg(body=ok)}, make_conf='PORTAGE_TMPDIR="/var/tmp"\n')
