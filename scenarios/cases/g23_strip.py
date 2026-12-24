import sys, os, subprocess; from g23_lib import *
def info(root):
    who = "portage " if "merge-portage-" in root else "portuale"
    out = []
    for d, _, files in os.walk(root + "/usr"):
        for f in files:
            p = os.path.join(d, f)
            with open(p, "rb") as h: head = h.read(8)
            if head[:4] == b"\x7fELF" or head == b"!<arch>\n":
                s = subprocess.run(["readelf", "-S", p], capture_output=True, text=True).stdout
                out.append("%s size=%d symtab=%d dbg=%d comment=%d" % (p[len(root):], os.path.getsize(p), ".symtab" in s, ".debug_info" in s, ".comment" in s))
    print("  [%s] %s" % (who, "; ".join(sorted(out))))
BODY = r'''S="${WORKDIR}"
src_compile() { echo 'int f(void){return 1;} int main(void){return f()-1;}' > m.c
 gcc -g m.c -o prog; gcc -g -shared -fPIC m.c -o libm1.so; gcc -g -c m.c -o m.o; ar rcs libm1.a m.o; }
src_install() { exeinto /usr/bin; doexe prog; exeinto /usr/lib; doexe libm1.so; insinto /usr/lib; doins libm1.a m.o
 exeinto /usr/nostrip; doexe prog
 %s
}'''
B = ["=dev-libs/a-1", "--color=n"]
def go(name, mc="", spec={}, extra="", config={}):
    merge_case(name, [B, info], {"dev-libs/a-1": {**spec, "BODY": BODY % extra}}, make_conf=mc, config=config)
A = sys.argv[1:]
def _keep(n): return not A or n in A
_g = go
def go(n, *a, **k):
    if _keep(n): _g(n, *a, **k)
go("default")
go("RESTRICT=strip", spec={"RESTRICT": "strip"})
go("FEATURES=nostrip", 'FEATURES="${FEATURES} nostrip"\n')
go("RESTRICT=strip + dostrip", spec={"RESTRICT": "strip", "EAPI": "8"}, extra="dostrip /usr/bin")
go("dostrip -x", extra="dostrip -x /usr/nostrip")
go("EAPI 5 default", spec={"EAPI": "5"})
go("FEATURES=splitdebug", 'FEATURES="${FEATURES} splitdebug"\n')
go("FEATURES=installsources splitdebug", 'FEATURES="${FEATURES} splitdebug installsources"\n')
go("PORTAGE_STRIP_FLAGS", 'PORTAGE_STRIP_FLAGS="--strip-debug"\n')
go("STRIP_MASK", spec={}, extra="", mc='STRIP_MASK="*/bin/prog"\n')
