"""installsources: what happens to the debug paths of an object excluded from stripping."""
import sys, re; sys.path.insert(0, "scenarios"); from merge import *
B = r'''
S="${WORKDIR}"
src_compile() { mkdir src; echo 'int main(void){return 0;}' > src/m.c; gcc -g "${S}/src/m.c" -o excl || die; cp excl stripped; }
src_install() { dobin excl stripped; [[ ${EAPI} != 6 ]] && dostrip -x /usr/bin/excl; }
pkg_postinst() {
	local f
	for f in excl stripped; do
		elog "$f: $(readelf --debug-dump=info "${EROOT}/usr/bin/$f" 2>/dev/null | grep -E 'DW_AT_(comp_dir|name).*(src|work)' | sed 's/.*: //;s/^/ /' | tr '\n' ' ')"
	done
	elog "sources: $(cd "${EROOT}" && find usr/src -type f 2>/dev/null | sort | tr '\n' ' ')"
}
'''
for label, fx in (("installsources", "splitdebug installsources"), ("installsources alone", "installsources"), ("control splitdebug", "splitdebug")):
    for eapi in ("8", "7"):
        merge_case(f"{label} EAPI {eapi}", [["=dev-libs/a-1", "--color=n"]], {"dev-libs/a-1": {"EAPI": eapi, "BODY": B}},
                   make_conf=f'FEATURES="${{FEATURES}} {fx}"\n')
