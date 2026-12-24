import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "g20_quickpkg2.py")).read().split("body = ")[0].split("from g20_lib import *")[1])
body = '''S="${WORKDIR}"
src_install() { insinto /usr/share/g20d; echo d > data; doins data; keepdir /var/lib/g20d /var/spool/g20d; fperms 0750 /var/lib/g20d; fperms 1777 /var/spool/g20d; }'''
M = modes("/usr", "/usr/share", "/var/lib/g20d", "/var/spool/g20d")
E = {"dev-libs/g20d-1": pkg(body=body)}
other = write("usr/share/keep", "x\n")
merge_case("quickpkg then merge on an empty ROOT", [["=dev-libs/g20d-1", C], M, ["quickpkg", "dev-libs/g20d"], to_pkgdir,
    ["--unmerge", "dev-libs/g20d", C], ["--usepkgonly", "=dev-libs/g20d-1", C], M], E)
merge_case("quickpkg then merge where the directories already exist", [["=dev-libs/g20d-1", C], other, ["quickpkg", "dev-libs/g20d"], to_pkgdir,
    ["--unmerge", "dev-libs/g20d", C], M, ["--usepkgonly", "=dev-libs/g20d-1", C], M], E)
merge_case("FEATURES=unmerge-backup package then merge", [["=dev-libs/g20d-1", C], ["--unmerge", "dev-libs/g20d", C], pkgdir,
    ["--usepkgonly", "=dev-libs/g20d-1", C], M], E, make_conf='FEATURES="${FEATURES} unmerge-backup"\n')
