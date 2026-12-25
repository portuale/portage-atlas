import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g28_lib import *
# dohtml (EAPI 5): default suffixes, -r, -A, -x, -p, and a failure with nothing to install.
body = '''S="${WORKDIR}"
src_install() {
    mkdir -p s/sub s/CVS d/x || die
    for f in s/a.html s/a.htm s/a.css s/a.js s/a.png s/a.jpg s/a.gif s/a.jpeg s/a.txt s/a.HTML s/a.svg s/sub/b.html s/CVS/c.html; do echo x > $f; done
    dohtml -r s || die
    dohtml -p plain -A txt s/a.txt s/a.html || die
    dohtml -r -x sub -p ex s || die
}'''
merge_case("dohtml EAPI 5", [["=dev-libs/h-1", C]], {"dev-libs/h-1": {"EAPI": "5", "BODY": body}})
simple = 'S="${WORKDIR}"\nsrc_install() { echo x > a.html; dohtml a.html || die; }'
merge_case("dohtml EAPI 5 one file", [["=dev-libs/h-1", C]], {"dev-libs/h-1": {"EAPI": "5", "BODY": simple}})
merge_case("control: docinto html + dodoc", [["=dev-libs/h-1", C]], {"dev-libs/h-1": {"EAPI": "5", "BODY": simple.replace("dohtml a.html", "docinto html; dodoc a.html")}})
# emaint: the module list and a check of everything on a healthy install.
merge_case("emaint modules", [["=dev-libs/a-1", C], ["BIN", "emaint", "--help"], ["BIN", "emaint", "--version"],
           ["BIN", "emaint", "--check", "all"], ["BIN", "emaint", "--check", "world"],
           writes({"/var/lib/portage/world": "dev-libs/a\ndev-libs/gone\n"}), ["BIN", "emaint", "--check", "world"],
           ["BIN", "emaint", "--fix", "world"]], {"dev-libs/a-1": {}}, show=["/var/lib/portage/world"])
