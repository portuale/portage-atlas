import sys, os; from g23_lib import *
def use_foo(root):
    p = os.path.dirname(root) + "/conf/etc/portage/package.use"
    open(p, "w").write("dev-libs/a foo\n")
def builddir(root): lsbuild(root, 2)
def ebs(fail):
    return {"dev-libs/a-1": {"IUSE": "foo", "BODY": '''S="${WORKDIR}"
src_configure() { echo "@@ configure foo=$(usex foo)"; echo $(usex foo) > conf; }
src_compile() { echo "@@ compile"; %s }
src_install() { echo "@@ install foo=$(usex foo)"; insinto /usr/s; newins conf x; }''' % fail}}
B = ["=dev-libs/a-1", "--color=n", "--quiet-build=n"]
# control: default FEATURES, keepwork, noclean: build, change USE, build again
for feat in ("", "keepwork", "noclean", "keeptemp"):
    merge_case("USE change then rebuild, FEATURES=%s" % feat, [B, use_foo, B], ebs(""),
               make_conf='FEATURES="${FEATURES} %s"\n' % feat, show=["/usr/s/x", "/var/db/pkg/dev-libs/a-1/USE"])
merge_case("failed build, USE change, retry", [B, use_foo, B], ebs('use foo || die "needs foo";'),
           show=["/usr/s/x", "/var/db/pkg/dev-libs/a-1/USE"])
