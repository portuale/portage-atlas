import sys; from g21_lib import *
E = {"dev-libs/a-1": A("1")}
def hdr(root):
    p = pk(root) + "/Packages"
    print("  ", side(root), open(p).read().split("\n\n")[0].replace("\n", " ; "))
merge_case("header-vars", [["-B", "=dev-libs/a-1", "--color=n", "-q"], hdr], E,
   make_conf='IUSE_IMPLICIT="x86"\nPORTAGE_BINHOST_TTL="3600"\nPORTAGE_BINHOST_HEADER_URI="http://example.invalid/p"\n')
