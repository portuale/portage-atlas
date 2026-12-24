import sys, time; from g21_remote_lib import *
E = {"dev-libs/a-1": A("1"), "dev-libs/a-2": A("2"), "dev-libs/c-1": {"RDEPEND": "dev-libs/a"}}
def nap(root): time.sleep(1.1)
def copy_to(sub):
    def publish_sub(root): publish(root, sub)
    return publish_sub
def newdep(root): open(d(root) + "/repo/dev-libs/c/c-1.ebuild", "w").write('EAPI=8\nSLOT=0\nKEYWORDS=x86\nRDEPEND="=dev-libs/a-2"\n')
P = lambda *a: ["-p", "-v", "--color=n", *a]
which = sys.argv[1:] or ["excl", "chdeps", "xpak", "xpaksig"]
if "excl" in which:
    merge_case("usepkg + exclude/include with ebuild fallback", [B(), B("2"), copy_to("binhost"), binrepos(NS()),
        P("-g", "-k", "--usepkg-exclude", "a", "dev-libs/a"), P("-g", "-k", "--usepkg-exclude", "=dev-libs/a-2", "dev-libs/a"),
        P("-g", "-k", "--usepkg-exclude", "dev-libs/*", "dev-libs/a"), P("-g", "-k", "--getbinpkg-exclude", "dev-*/a", "dev-libs/a"),
        P("-g", "-k", "--usepkg-include", "dev-libs/c", "dev-libs/a"), P("-g", "-k", "--usepkg-exclude", "a:0", "dev-libs/a")], E)
if "chdeps" in which:
    merge_case("changed deps remote", [["-B", "--nodeps", "-q", "--color=n", "=dev-libs/c-1"], copy_to("binhost"), binrepos(NS()), newdep,
        P("-g", "-k", "dev-libs/c"), P("-g", "-k", "--binpkg-changed-deps=y", "dev-libs/c"), P("-g", "-k", "--binpkg-changed-deps=n", "dev-libs/c"), P("-G", "--binpkg-changed-deps=y", "dev-libs/c")], E)
if "xpak" in which:
    merge_case("xpak remote", [B(), B(), copy_to("binhost"), binrepos(NS()), ["-G", "-v", "--color=n", "dev-libs/a"], dl], E, make_conf='BINPKG_FORMAT="xpak"\n')
if "xpaksig" in which:
    merge_case("xpak remote verify-signature default", [B(), copy_to("binhost"), binrepos(("h", "binhost", "")), P("-g", "-K", "dev-libs/a")], E, make_conf='BINPKG_FORMAT="xpak"\n')
