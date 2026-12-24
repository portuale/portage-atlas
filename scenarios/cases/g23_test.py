import sys; from g23_lib import *
def eb(extra, body=None):
    d = {"IUSE": "test", "BODY": 'S="${WORKDIR}"\n' + (body or '''src_test() { echo "@@ test runs"; }
src_install() { echo "@@ install usetest=$(usex test) has_test=$(has test ${FEATURES} && echo y || echo n)"; insinto /usr/s; echo x >x; doins x; }''')}
    d.update(extra); return d
B = ["--color=n", "--quiet-build=n"]
T = 'FEATURES="${FEATURES} test"\n'
def go(name, spec, mc=T, config={}, show=()):
    merge_case(name, [["=dev-libs/a-1", *B]], {"dev-libs/a-1": spec, "dev-libs/dep-1": {}}, make_conf=mc, config=config,
               show=["/var/db/pkg/dev-libs/a-1/USE", *show])
go("plain FEATURES=test", eb({}))
go("RESTRICT=test", eb({"RESTRICT": "test"}))
go("RESTRICT=!test? ( test ) with USE=-test, FEATURES=-test", eb({"RESTRICT": "!test? ( test )"}), mc="")
go("USE=test without FEATURES=test", eb({}), mc='USE="test"\n')
go("package.use -test with FEATURES=test", eb({}), config={"package.use": "dev-libs/a -test\n"})
go("PROPERTIES=test_network", eb({"PROPERTIES": "test_network", "RESTRICT": "test"}))
go("failing test", eb({}, 'src_test() { die "test broke"; }\nsrc_install() { echo "@@ install"; }'))
go("failing test, test-fail-continue", eb({}, 'src_test() { die "test broke"; }\nsrc_install() { echo "@@ install TEST_FAIL=${PORTAGE_TEST_STATUS}"; }'), mc='FEATURES="${FEATURES} test test-fail-continue"\n')
go("default src_test with failing make check", eb({}, 'src_compile() { printf "check:\\n\\tfalse\\n" > Makefile; }\nsrc_install() { echo "@@ install"; }'))
go("default src_test with make test", eb({}, 'src_compile() { printf "test:\\n\\techo @@ make-test\\n" > Makefile; }\nsrc_install() { echo "@@ install"; }'))
go("package.env FEATURES=test", eb({}), mc="", config={"package.env": "dev-libs/a t\n", "env/t": 'FEATURES="test"\n'})
go("package.env FEATURES=-test", eb({}), config={"package.env": "dev-libs/a t\n", "env/t": 'FEATURES="-test"\n'})
