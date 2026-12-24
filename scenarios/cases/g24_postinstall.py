"""Portage's work on ${D} after src_install: .la files, non-UTF-8 names, .desktop, soname links."""
import sys, re, os, types, subprocess; sys.path.insert(0, "scenarios"); from merge import *
import merge
_run = subprocess.run
def joined(cmd, **kw):
    if kw.pop("capture_output", False):
        kw.update(stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    q = _run(cmd, **kw)
    return types.SimpleNamespace(returncode=q.returncode, stdout=q.stdout, stderr="")
merge.subprocess = types.SimpleNamespace(run=joined)
W = 'S="${WORKDIR}"\n'
def run(label, body, show=(), eapi="8", spec=None, **kw):
    only = sys.argv[1:]
    if only and label.split()[0] not in only: return
    merge_case(label, [["=dev-libs/a-1", "--color=n", "--quiet-build=n"]],
               {"dev-libs/a-1": {"EAPI": eapi, "BODY": W + body, **(spec or {})}}, show=show, **kw)
LA = r'''src_install() {
	dodir /usr/lib64
	printf '%s\n' "# libfoo.la - a libtool library file" "dlname=''" "library_names=''" "old_library='libfoo.a'" \
		"dependency_libs=' -L/usr/lib64 -L/usr/lib64 /usr/lib64/libbar.la -lz -lz'" "installed=yes" "libdir='/usr/lib64'" > "${ED}/usr/lib64/libfoo.la"
	echo a > "${ED}/usr/lib64/libfoo.a"
}
'''
for e in ("7", "8"):
    run(f"la fixlafiles EAPI {e}", LA, show=["/usr/lib64/libfoo.la"], eapi=e)
NAME = 'src_install() { dodir /usr/share/a; echo x > "${ED}/usr/share/a/$(printf \'bad\\377name\')"; echo y > "${ED}/usr/share/a/ok"; }\n'
for e in ("7", "8"):
    run(f"utf8 non-UTF-8 file name EAPI {e}", NAME, eapi=e)
DESK = r'''src_install() { insinto /usr/share/applications; printf '[Desktop Entry]\nType=Nonsense\nName=a\n' > a.desktop; doins a.desktop; }
'''
run("desktop invalid .desktop file", DESK)
SO = r'''src_compile() { echo 'int f(void){return 1;}' > f.c; gcc -shared -fPIC -Wl,-soname,libf.so.1 f.c -o libf.so.1.0 || die; }
src_install() { exeinto /usr/lib; doexe libf.so.1.0; }
'''
run("soname missing soname symlink", SO)
