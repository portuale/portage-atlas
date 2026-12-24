import sys; from g23_lib import *
B = ["=dev-libs/a-1", "--color=n", "--quiet-build=n"]
bashrc = r'''[[ ${EBUILD_PHASE} != depend ]] && echo "@@ bashrc phase=${EBUILD_PHASE}"
for _p in pkg_pretend pkg_setup src_unpack src_prepare src_configure src_compile src_install pkg_preinst pkg_postinst pkg_prerm pkg_postrm; do
 eval "pre_${_p}() { echo \"@@ pre_${_p}\"; }; post_${_p}() { echo \"@@ post_${_p}\"; }"
done
my_die() { echo "@@ die hook phase=${EBUILD_PHASE}"; }
[[ ${EBUILD_PHASE} != depend ]] && register_die_hook my_die
my_succ() { echo "@@ success hook phase=${EBUILD_PHASE}"; }
[[ ${EBUILD_PHASE} != depend ]] && register_success_hook my_succ
true'''
EB = {"BODY": 'S="${WORKDIR}"\nsrc_install() { insinto /usr/s; echo x >x; doins x; }'}
merge_case("bashrc hooks", [B, ["--unmerge", "dev-libs/a", "--color=n"]], {"dev-libs/a-1": EB}, config={"bashrc": bashrc})
merge_case("die hook", [B], {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\nsrc_compile() { die x; }'}}, config={"bashrc": bashrc})
merge_case("die hook, preinst", [B], {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\npkg_preinst() { die x; }'}}, config={"bashrc": bashrc})
merge_case("package.env bashrc-like env file functions", [B], {"dev-libs/a-1": EB}, config={"package.env": "dev-libs/a t\n", "env/t": 'echo "@@ env file ${EBUILD_PHASE}"\npost_src_install() { echo "@@ env post_src_install"; }\n'})
merge_case("env/cat/pn", [B], {"dev-libs/a-1": EB}, config={"env/dev-libs/a": 'post_src_install() { echo "@@ env cat/pn post_src_install"; }\npost_pkg_postinst() { echo "@@ env cat/pn postinst"; }\n', "env/dev-libs/a-1": 'post_src_compile() { echo "@@ env cat/pf"; }\n'})
