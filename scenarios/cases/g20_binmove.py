import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
upd = "move dev-libs/a dev-libs/c\nslotmove dev-libs/d 0 2\n"
for fmt in ("gpkg", "xpak"):
    E = {"dev-libs/a-1": pkg(), "dev-libs/c-1": pkg(), "dev-libs/d-1": pkg(), "dev-libs/oth-1": pkg(),
         "dev-libs/b-1": pkg("dev-libs/a dev-libs/d:0"), "dev-libs/x-1": pkg("!dev-libs/a")}
    merge_case("binpkg moves " + fmt, [["--buildpkgonly", "--nodeps", "dev-libs/a", "dev-libs/b", "dev-libs/d", "dev-libs/x", C],
        write("profiles/updates/4Q-2026", upd, repo=True), ["--oneshot", "dev-libs/oth", C], pkgdir,
        ["--usepkgonly", "--nodeps", "dev-libs/c", "dev-libs/b", "dev-libs/d", "dev-libs/x", C]],
        E, make_conf=f'BINPKG_FORMAT="{fmt}"\n',
        show=["/var/db/pkg/dev-libs/b-1/RDEPEND", "/var/db/pkg/dev-libs/x-1/RDEPEND", "/var/db/pkg/dev-libs/d-1/SLOT", "/var/db/pkg/dev-libs/c-1/PF", "/var/db/pkg/dev-libs/c-1/CATEGORY"])
