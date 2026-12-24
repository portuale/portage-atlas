import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
body = '''S="${WORKDIR}"
MYVAR="line one
line two"
src_install() { insinto /x; echo a > ${PF}; doins ${PF}; }'''
E = {"dev-libs/g20aux-1": pkg(body=body, slot="2/3", DESCRIPTION="a  b", HOMEPAGE="http://a  http://b")}
q = ["portageq", "metadata", "@ROOT@", "installed", "dev-libs/g20aux-1", "SLOT", "EAPI", "HOMEPAGE", "DESCRIPTION", "MYVAR", "CATEGORY", "PF", "repository", "NOPE", "COUNTER"]
def badslot(root):
    d = root + "/var/db/pkg/dev-libs/g20aux-1/"
    os.unlink(d + "metadata"); open(d + "SLOT", "w").write("!!\n")
def counter(root):
    d = root + "/var/db/pkg/dev-libs/g20aux-1/"
    print("  COUNTER", open(d + "COUNTER").read().strip(), end="; ")
    p = root + "/var/cache/edb/counter"
    print("edb/counter", open(p).read().strip() if os.path.exists(p) else "absent")
merge_case("aux_get and counter", [["dev-libs/g20aux", C], q, counter,
    write("var/cache/edb/counter", "900\n"), ["--oneshot", "dev-libs/g20aux", C], counter,
    write("var/cache/edb/counter", "junk\n"), ["--oneshot", "dev-libs/g20aux", C], counter], E)
