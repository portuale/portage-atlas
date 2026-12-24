import sys; from g19_lib import *
def U(*a): return ["--unmerge", *a, "--color=n"]
def m(*a): return ["-1", "--nodeps", *a, "--color=n"]
which = sys.argv[1]

def multi(dirs, soname_old="1", **kw):
    """lib-1 and lib-2 (bumped soname) plus app use-1."""
    return {"dev-libs/lib-1": lib("1", "1.0.0", libdir=dirs, **kw), "dev-libs/lib-2": lib("2", "2.0.0", libdir=dirs, **kw),
            "app-misc/use-1": app("1")}

if which == "rpath":  # private directory reachable only through the consumer's RUNPATH
    E = multi("/usr/lib/priv")
    E["app-misc/use-1"]["BODY"] = E["app-misc/use-1"]["BODY"].replace("gcc -o use m.c ./libfoo.so.1", "gcc -o use m.c ./libfoo.so.1 -Wl,--enable-new-dtags,-rpath,/usr/lib/priv")
    merge_case("rpath", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/lib-2")], E, show=(REG,))
if which == "origin":
    E = multi("/usr/lib/priv")
    E["app-misc/use-1"]["BODY"] = E["app-misc/use-1"]["BODY"].replace("gcc -o use m.c ./libfoo.so.1", r"gcc -o use m.c ./libfoo.so.1 -Wl,-rpath,'\$ORIGIN/../lib/priv'")
    merge_case("origin", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/lib-2")], E, show=(REG,))
if which == "envd":  # directory known only through env.d LDPATH
    E = multi("/opt/foo/lib")
    E["app-misc/env-1"] = {"BODY": 'S="${WORKDIR}"\nsrc_install() { echo LDPATH=/opt/foo/lib > 50foo; doenvd 50foo; }'}
    merge_case("envd", [m("=app-misc/env-1"), m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/lib-2")], E, show=(REG, "/etc/ld.so.conf"))
if which == "nopath":  # consumer cannot find the library at all: nothing to preserve
    E = multi("/opt/foo/lib")
    merge_case("nopath", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/lib-2")], E, show=(REG,))
if which == "other":  # another package provides the same soname
    E = multi("/usr/lib")
    E["dev-libs/compat-1"] = lib("1", "1.5.0", links=False, libdir="/usr/lib64")
    merge_case("other-lib64", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/compat-1"), m("=dev-libs/lib-2")], E, show=(REG,))
if which == "chain":  # libfoo.so.1 needs libbar.so.1, both disappear
    def two(v):
        return {"BODY": f'''S="${{WORKDIR}}"
src_compile() {{
  echo 'int bar(void){{return 0;}}' > b.c
  gcc -shared -fPIC -Wl,-soname,libbar.so.{v} -o libbar.so.{v} b.c || die
  echo 'int bar(void); int foo(void){{return bar();}}' > l.c
  gcc -shared -fPIC -Wl,-soname,libfoo.so.{v} -o libfoo.so.{v} l.c ./libbar.so.{v} || die
}}
src_install() {{ insinto /usr/lib; insopts -m0755; doins libbar.so.{v} libfoo.so.{v}; }}'''}
    merge_case("chain", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/lib-2"), U("app-misc/use")],
        {"dev-libs/lib-1": two(1), "dev-libs/lib-2": two(2), "app-misc/use-1": app("1")}, show=(REG,))
if which == "self":  # only the package's own binary used the old library
    def pk(v):
        e = app(str(v), dep="", bin="mine"); l = lib(str(v), f"{v}.0.0")
        e["BODY"] = f'''S="${{WORKDIR}}"
src_compile() {{ echo 'int foo(void){{return 0;}}' > s.c; gcc -shared -fPIC -Wl,-soname,libfoo.so.{v} -o libfoo.so.{v} s.c || die
  echo 'int foo(void); int main(void){{return foo();}}' > m.c; gcc -o mine m.c ./libfoo.so.{v} || die; }}
src_install() {{ insinto /usr/lib; doins libfoo.so.{v}; dobin mine; }}'''
        return e
    merge_case("self", [m("=dev-libs/lib-1"), m("=dev-libs/lib-2")], {"dev-libs/lib-1": pk(1), "dev-libs/lib-2": pk(2)}, show=(REG,))
if which == "registry":
    E = multi("/usr/lib")
    def rm_so(r): os.remove(r + "/usr/lib/libfoo.so.1.0.0")
    def corrupt(r):
        with open(r + REG, "w") as f: f.write("{garbage")
    merge_case("pruneNonExisting", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/lib-2"), rm_so, m("=app-misc/use-1")], E, show=(REG,))
    merge_case("corrupt", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), corrupt, m("=dev-libs/lib-2")], E, show=(REG,))
if which == "takeover":  # a preserved library path installed again
    E = multi("/usr/lib")
    merge_case("takeover", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/lib-2"), m("=dev-libs/lib-1"), U("app-misc/use")], E, show=(REG,))
    E["dev-libs/compat-1"] = lib("1", "1.0.0", dev=False)
    merge_case("takeover-other", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/lib-2"), m("=dev-libs/compat-1"), U("app-misc/use"), m("=dev-libs/lib-2")], E, show=(REG,))
if which == "slot":
    E = {"dev-libs/lib-1": lib("1", "1.0.0", slot="1"), "dev-libs/lib-2": lib("2", "2.0.0", slot="2", links=False), "app-misc/use-1": app("1")}
    merge_case("slot-unmerge", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/lib-2"), U("dev-libs/lib:1"), ["-p", "@preserved-rebuild", "--color=n"]], E, show=(REG,))
    merge_case("depclean", [m("=dev-libs/lib-1"), m("=app-misc/use-1"), m("=dev-libs/lib-2"), ["--prune", "dev-libs/lib", "--nodeps", "--color=n"]], E, show=(REG,))
