import sys, os, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
def to_pkgdir(root):
    """sestante writes under ROOT's own PKGDIR: move it to the configured one."""
    src = root + "/var/cache/binpkgs"
    if os.path.isdir(src):
        shutil.copytree(src, os.path.join(os.path.dirname(root), "pkgdir"), dirs_exist_ok=True)
        shutil.rmtree(src)
body = '''S="${WORKDIR}"
src_install() { insinto /usr/share/a; echo d > data; doins data; insinto /etc; echo u > g20u; doins g20u; echo m > g20m; doins g20m; }'''
def edit(root):
    open(root + "/etc/g20m", "w").write("modified\n")
E = {"dev-libs/g20qc-1": pkg(body=body)}
for label, qargs in [("default", []), ("include-unmodified-config", ["--include-unmodified-config=y"]), ("include-config", ["--include-config=y"])]:
    merge_case("quickpkg round trip " + label, [["=dev-libs/g20qc-1", C], edit, ["quickpkg", "dev-libs/g20qc", *qargs], to_pkgdir,
        ["--unmerge", "dev-libs/g20qc", C], remove("/etc/g20m", "/etc/g20u"), ["--usepkgonly", "=dev-libs/g20qc-1", C], cat("/etc/g20m", "/etc/g20u", "/var/db/pkg/dev-libs/g20qc-1/CONTENTS")],
        E, show=["/etc/g20u", "/etc/g20m"])
