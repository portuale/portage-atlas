"""Built-in preinst/postinst QA checks (50xdg-utils) for a package that forgets the xdg calls."""
import sys, re, types, subprocess; sys.path.insert(0, "scenarios"); from merge import *
B = r'''
S="${WORKDIR}"
src_install() {
	printf '[Desktop Entry]\nType=Application\nName=a\nExec=a\nMimeType=text/x-a;\n' > a.desktop
	insinto /usr/share/applications; doins a.desktop
	echo '[Icon Theme]' > index.theme; insinto /usr/share/icons/hicolor; doins index.theme
	printf 'x' > i.png; insinto /usr/share/icons/hicolor/48x48/apps; doins i.png
}
'''
for e in ("7", "8"):
    merge_case(f"xdg caches not updated by the ebuild EAPI {e}", [["=dev-libs/a-1", "--color=n"]], {"dev-libs/a-1": {"EAPI": e, "BODY": B}},
               show=["/usr/share/applications/mimeinfo.cache", "/usr/share/icons/hicolor/icon-theme.cache"])
