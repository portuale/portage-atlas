import sys; from g19_lib import *
N = ["--color=n"]
def U(*a): return ["--unmerge", *a, "--color=n"]
def m(*a): return ["-1", *a, "--color=n"]
def rm_use(r): os.remove(r + "/usr/bin/use")

E = {"dev-libs/lib-1": lib("1", "1.0.0"), "dev-libs/lib-2": lib("2", "2.0.0"), "app-misc/use-1": app("1")}
which = sys.argv[1]
if which == "bump":
    merge_case("bump", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/lib-2"),
        ["-p", "@preserved-rebuild", "--color=n"], U("app-misc/use"), m("=dev-libs/lib-2")], E, show=(REG,))
if which == "unmerge":
    merge_case("unmerge", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), U("dev-libs/lib"),
        ["-p", "@preserved-rebuild", "--color=n"], ["portageq", "list_preserved_libs", "/"], m("=dev-libs/lib-2"), U("app-misc/use")], E, show=(REG,))
if which == "rebuild":
    E2 = dict(E)
    E2["app-misc/use-1"] = {"BODY": '''S="${WORKDIR}"
src_compile() {
  v=1; [[ -e ${ROOT}/var/db/pkg/dev-libs/lib-2 ]] && v=2
  echo 'int foo(void){return 0;}' > s.c
  gcc -shared -fPIC -Wl,-soname,libfoo.so.$v -o libfoo.so.$v s.c || die
  echo 'int foo(void); int main(void){return foo();}' > m.c
  gcc -o use m.c ./libfoo.so.$v || die
}
src_install() { dobin use; }''', "RDEPEND": "dev-libs/lib"}
    merge_case("rebuild", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/lib-2"),
        ["@preserved-rebuild", "--color=n"]], E2, show=(REG,))
if which == "nofeat":
    merge_case("nofeat", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/lib-2")], E,
        make_conf=f'FEATURES="{FEATURES} -preserve-libs"\n', show=(REG,))
