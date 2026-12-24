import sys; from g23_lib import *
def builddir(root): lsbuild(root, 2)
EB = {"BODY": 'S="${WORKDIR}"\nsrc_compile() { echo c > obj; }\nsrc_install() { insinto /usr/s; echo x >x; doins x; }'}
FB = {"BODY": 'S="${WORKDIR}"\nsrc_compile() { echo c > obj; die nope; }'}
B = ["--color=n"]
for feat in sys.argv[1:]:
    mc = 'FEATURES="${FEATURES} %s"\n' % feat.replace("+", " ") if feat != "none" else ""
    merge_case("ok " + feat, [["=dev-libs/ok-1", *B], builddir], {"dev-libs/ok-1": EB}, make_conf=mc)
    merge_case("fail " + feat, [["=dev-libs/bad-1", *B], builddir], {"dev-libs/bad-1": FB}, make_conf=mc)
