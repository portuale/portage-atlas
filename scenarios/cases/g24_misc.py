"""eindent (EAPI 10), elog output, die, QA checks, estrip."""
import sys, os, difflib, re; sys.path.insert(0, "scenarios"); from merge import *
import merge, subprocess, types
# Own copy of the bed's run(), with stderr joined to stdout, to see the real order.
_run = subprocess.run
def joined(cmd, **kw):
    if kw.pop("capture_output", False):
        kw.update(stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    q = _run(cmd, **kw)
    return types.SimpleNamespace(returncode=q.returncode, stdout=q.stdout, stderr="")
merge.subprocess = types.SimpleNamespace(run=joined)

def run(label, eapi, body, extra_vars=None, **kw):
    merge_case(f"{label} EAPI {eapi}", [["=dev-libs/a-1", "--color=n", "--quiet-build=n"]],
               {"dev-libs/a-1": {"EAPI": eapi, "BODY": body, **(extra_vars or {})}}, **kw)
    r = merge._RESULTS[-1]
    a, b = (re.sub(r"\x1b\[[0-9;]*[mACK]", "", r[s]["out"]).splitlines() for s in ("portage", "portuale"))
    print("---- output diff")
    print("\n".join(difflib.unified_diff(a, b, lineterm="", n=1)))

INDENT = r'''
S="${WORKDIR}"
pkg_setup() { einfo plain; eindent; einfo one; eindent; ewarn two; elog three; eerror four; ebegin five; eend 0; eoutdent; eoutdent; einfo back; }
src_install() { eoutdent; eindent; dodir /usr/share/a; }
pkg_postinst() { einfo after; }
'''
ELOG = r'''
S="${WORKDIR}"
pkg_setup() { einfo "i setup"; elog "l setup"; ewarn "w setup"; eqawarn "q setup"; eerror "e setup"; einfon "no-nl"; echo; ebegin beg; eend 1 "bad thing"; ebegin ok; eend 0; }
src_install() { dodir /usr/share/a; elog $'multi\nline \e[31mred'; ewarn; eerror "back\\slash %s"; }
pkg_preinst() { elog "l preinst"; }
pkg_postinst() { elog "l postinst"; ewarn "w postinst"; printf 'plain stdout\n'; }
'''
def die(how):
    return 'S="${WORKDIR}"\nhelper() { %s; }\nsrc_compile() { helper; }\nsrc_install() { :; }\n' % how
QA = r'''
S="${WORKDIR}"
src_install() {
	insinto /usr/share/a; echo x > x; doins x
	dodir /usr/local/bin /var/run/a /run/lock/a /usr/share/man/man1 /etc/env.d /usr/lib64 /usr/lib/udev/rules.d /etc/udev/rules.d /usr/share/appdata /usr/share/doc/${PF} /usr/share/doc/other /var/cache/a /var/lib/a /usr/man /usr/info /usr/X11R6 /opt /usr/share/info /etc/systemd/system /usr/lib/systemd/system /etc/tmpfiles.d /usr/lib/tmpfiles.d /usr/lib/modules /usr/share/bash-completion/completions /etc/init.d /etc/conf.d
	insinto /etc/udev/rules.d; newins x a.rules
	insinto /usr/lib/udev/rules.d; newins x b
	insinto /etc/env.d; newins x 50a
	insinto /usr/share/doc/${PF}; newins x a.gz; newins x b.bz2
	insinto /usr/share/man/man1; newins x a.1; newins x a
	insinto /usr/share/appdata; newins x a.appdata.xml
	insinto /usr/lib/systemd/system; printf '[Service]\nExecStart=/bin/true\n[Install]\nWantedBy=multi-user.target\n' > u.service; doins u.service
	insinto /etc/init.d; printf '#!/sbin/runscript\nstart() { :; }\n' > s; doins s; fperms 755 /etc/init.d/s
	exeinto /usr/bin; printf 'echo no shebang\n' > ns; doexe ns
	printf '#!/bin/sh\n' > w; insinto /usr/bin; doins w
	insinto /usr/lib64; echo "/* GNU ld script */" > libz.so; doins libz.so; echo nothing > libfoo.a; doins libfoo.a
	printf '%s\n' "libdir='/usr/lib64'" "old_library='libbar.a'" "library_names=''" > libbar.la; doins libbar.la
	echo "${D}/usr/share" > "${ED}/usr/share/a/refs.pc"; insinto /usr/lib64/pkgconfig; newins "${ED}/usr/share/a/refs.pc" r.pc
	echo x > "${ED}/usr/share/a/ww"; chmod 0666 "${ED}/usr/share/a/ww"
	echo x > "${ED}/usr/share/a/suid"; chmod 4755 "${ED}/usr/share/a/suid"
	mkdir "${ED}/usr/share/a/wwd"; chmod 0777 "${ED}/usr/share/a/wwd"
}
'''
STRIP = r'''
S="${WORKDIR}"
src_compile() {
	echo 'int f(void){return 1;}' > f.c; echo 'int f(void); int main(void){return f();}' > m.c
	gcc -g -shared -fPIC -Wl,-soname,libf.so.1 f.c -o libf.so.1.0 || die
	gcc -g m.c f.c -o prog || die
	gcc -g -c f.c -o f.o && ar rcs libf.a f.o || die
	gcc -g -no-pie m.c f.c -o excl || die
}
src_install() {
	dolib.so libf.so.1.0; dosym libf.so.1.0 /usr/$(get_libdir 2>/dev/null || echo lib)/libf.so.1
	dolib.a libf.a; dobin prog excl; newbin prog keep
	insinto /usr/lib/debug-x; doins f.o
	ln "${ED}/usr/bin/prog" "${ED}/usr/bin/hard"
	dostrip -x /usr/bin/excl /usr/bin/keep
	docompress -x /usr/share/doc
}
pkg_postinst() { for f in "${EROOT}"/usr/bin/* "${EROOT}"/usr/lib/*; do [[ -f $f ]] && elog "${f##*/} $(readelf -S "$f" 2>/dev/null | grep -cE 'debug_info|symtab|gnu_debuglink|GCC_command')"; done; }
'''
which = sys.argv[1:] or ["indent", "elog", "die", "qa", "strip"]
if "indent" in which: run("eindent", "10", INDENT)
if "elog" in which: run("elog", "8", ELOG)
if "die" in which:
    for how, e in (('die "custom msg"', "8"), ('false || die', "7"), ('( die sub ); true', "8"), ('die -n nf; true', "8"),
                   ('nonfatal die -n nf; echo survived $?', "8"), ('echo x | while read a; do die inpipe; done; echo after', "8"),
                   ('assert "no"', "8"), ('false | true; assert "pipe"', "8"), ('nonfatal emake nothing-here; die "rc $?"', "7"),
                   ('false; default_src_compile; nosuchcommand; die end', "8"), ('pipestatus || die ps', "9")):
        run("die " + how, e, die(how))
if "qa" in which:
    run("qa", "8", QA)
    run("qa", "7", QA)
if "strip" in which:
    run("strip", "8", STRIP)
    run("strip splitdebug", "7", STRIP, make_conf='FEATURES="${FEATURES} splitdebug compressdebug"\n')
    run("strip installsources", "8", STRIP, make_conf='FEATURES="${FEATURES} splitdebug installsources"\n')
    run("strip nostrip", "8", STRIP, make_conf='FEATURES="${FEATURES} nostrip"\n')
    run("strip RESTRICT installsources", "8", STRIP.replace("dostrip -x /usr/bin/excl /usr/bin/keep", ":"), {"RESTRICT": "strip"}, make_conf='FEATURES="${FEATURES} splitdebug installsources"\n')
