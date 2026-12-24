"""doins through an image symlink that leaves ${D} (the target is inside ${T})."""
import sys; sys.path.insert(0, "scenarios"); from merge import *
B = r'''
S="${WORKDIR}"
src_install() {
	mkdir "${T}/outside"; echo x > x
	dodir /usr/share/a; ln -s "${T}/outside" "${ED}/usr/share/a/l"
	insinto /usr/share/a/l; nonfatal doins x; einfo "doins rc=$? outside=[$(ls "${T}/outside")]"
}
'''
for e in ("7", "8"):
    merge_case(f"doins leaving D EAPI {e}", [["=dev-libs/a-1", "--color=n", "--quiet-build=n"]], {"dev-libs/a-1": {"EAPI": e, "BODY": B}})
