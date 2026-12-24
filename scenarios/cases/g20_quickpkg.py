import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
body = '''S="${WORKDIR}"
src_install() { insinto /usr/share/a; echo d > data; doins data; dosym data /usr/share/a/l; keepdir /var/lib/a; insinto /etc; echo u > u; doins u; echo m > m; doins m; }'''
def edit(root):
    open(root + "/etc/m", "w").write("modified\n")
def rmdata(root):
    os.unlink(root + "/usr/share/a/data")
E = {"dev-libs/g20qa-1": pkg(body=body), "dev-libs/g20qa-2": pkg(body=body), "dev-libs/g20qb-1": pkg(body=body.replace("/a", "/b").replace("> u; doins u", "> ub; doins ub").replace("> m; doins m", "> mb; doins mb"))}
for label, qargs in [("default", []), ("include-unmodified-config", ["--include-unmodified-config=y"])]:
    merge_case("quickpkg " + label, [["=dev-libs/g20qa-1", C], edit, ["quickpkg", "dev-libs/g20qa", *qargs], ["--unmerge", "dev-libs/g20qa", C],
        remove("/etc/m", "/etc/u"), ["--usepkgonly", "=dev-libs/g20qa-1", C]], E, show=["/etc/u", "/etc/m", "/etc/._cfg0000_m"])
merge_case("quickpkg bad atom / missing file / pattern", [["=dev-libs/g20qa-1", "dev-libs/g20qb", C], ["quickpkg", "dev-libs/nothere"], ["quickpkg", "dev-libs/nothere", "dev-libs/g20qa"],
    rmdata, ["quickpkg", "=dev-libs/g20qa-1"], ["quickpkg", "dev-libs/*"], pkgdir], E)
merge_case("quickpkg @world", [["=dev-libs/g20qa-1", C], ["quickpkg", "@world"], ["quickpkg", "@installed"], pkgdir], E)
