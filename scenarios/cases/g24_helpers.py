"""Install helpers, econf, unpack, eapply, docompress, einstalldocs under EAPI 7-10."""
import sys, os, difflib; sys.path.insert(0, "scenarios"); from merge import *
import merge, re
_orig = merge.Side._content
def _content(self, rel, path):
    # The bed hashes large database files; keep CONTENTS readable (own copy of its rule).
    if rel.endswith("/CONTENTS"):
        t = self.norm(open(path).read())
        return repr("\n".join(sorted(re.sub(r"^((?:obj|sym) .*?) \d+$", r"\1 MTIME", t, flags=re.M).splitlines())))
    return _orig(self, rel, path)
merge.Side._content = _content

PATCH = "--- a/pf\n+++ b/pf\n@@ -1 +1 @@\n-one\n+two\n"
UPATCH = "--- a/pf\n+++ b/pf\n@@ -1 +1 @@\n-two\n+three\n"
BODY = r'''
S="${WORKDIR}/s"
DOCS=( README "sp ace" docdir )
HTML_DOCS=( htm/. )
R() { echo "$1 rc=$2" >> "${T}/rep"; }
src_unpack() {
	mkdir -p s/tree/sub s/tree/empty s/docdir s/htm s/x s/man s/inc
	cd s
	for f in README "sp ace" docdir/d htm/i.html x/f tree/a tree/.hid tree/sub/b man/p.1 man/q.de.1 man/r.3.gz inc/h.h lib.so lib.a de.mo big; do echo "content of $f" > "$f"; done
	for i in $(seq 300); do echo "line $i of the big file"; done > big
	cp big tree/big
	chmod 4711 tree/a; chmod 600 x/f
	ln -s a tree/la; ln -s sub tree/ld; ln -s /nonexist tree/dangling; ln -s x/f lnk; ln -s x lnkd
	echo one > pf
	printf '#!/bin/sh\necho "ARGS: $*" > "%s/econf.args"\n[ "$1" = --help ] && echo "--disable-dependency-tracking --disable-silent-rules --docdir --htmldir --datarootdir --disable-static --with-sysroot"\nexit 0\n' "${T}" > configure
	chmod +x configure
	mkdir u && cd u && echo u1 > u1 && chmod 700 u1 && tar czf ../a.tar.gz u1 && tar cJf ../b.TAR.XZ u1 && tar cf ../c.tar u1 && gzip -c u1 > ../d.gz && tar cjf ../e.tbz2 u1
	cd .. && rm -rf u && mkdir un && cd un
	unpack ./../a.tar.gz; R unpack-gz $?
	ls -l u1 | cut -c1-10 >> "${T}/rep"; rm -f u1
	unpack "${WORKDIR}/s/b.TAR.XZ"; R unpack-XZ $?
	ls >> "${T}/rep"
	echo zz > z.unknown; unpack ./z.unknown; R unpack-unknown $?
	unpack ./../d.gz; R unpack-dgz $?
	ls >> "${T}/rep"
}
src_prepare() {
	printf -- "%s" "--- a/pf
+++ b/pf
@@ -1 +1 @@
-one
+two
" > "${T}/p.patch"
	eapply "${T}/p.patch"; R eapply $?
	eapply_user; R eapply_user $?
	eapply_user; R eapply_user2 $?
	cat pf >> "${T}/rep"
}
src_configure() {
	econf --foo="a b"; R econf $?
	cat "${T}/econf.args" >> "${T}/rep"
}
src_install() {
	insinto /usr/share/a
	doins -r tree; R doins-r $?
	nonfatal doins tree; R doins-dir-no-r $?
	nonfatal doins nothing; R doins-missing $?
	nonfatal doins README nothing; R doins-partial $?
	nonfatal doins tree README; R doins-dir-and-file $?
	insinto /usr/share/a/ln; doins lnk; R doins-symlink $?
	insinto /usr/share/a/lnd; doins -r lnkd; R doins-symlinkdir $?
	insinto /usr/share/a/lnd2; doins -r lnkd/; R doins-symlinkdir-slash $?
	insinto /usr/share/a/dot; doins -r tree/sub/.; R doins-dot $?
	( insinto /usr/share/a/opt; insopts -m0600; diropts -m0700; doins -r tree/sub; R doins-opts $?
	  insopts -m u=rwx; doins README; R doins-symbolicmode $?
	  insopts -p -m0640; doins x/f; R doins-p $?
	  insopts --bogus; nonfatal doins README; R doins-bogus $? )
	echo stdin | newins - fromstdin; R newins-stdin $?
	nonfatal newins README; R newins-onearg $?
	dobin x/f; dosbin x/f; R dobin $?
	exeinto /usr/libexec/a; doexe x/f lnk; R doexe $?
	newexe x/f nx
	dolib.so lib.so; dolib.a lib.a; R dolib $?
	into /opt/a; dobin x/f; newlib.so lib.so n.so; into /usr
	doman man/p.1 man/q.de.1 man/r.3.gz; R doman $?
	newman man/p.1 renamed.8
	nonfatal doman README; R doman-bad $?
	doman -i18n=it man/p.1
	if [[ ${EAPI} != 9 ]]; then domo de.mo; R domo $?; fi
	doheader -r inc; newheader inc/h.h n.h; R doheader $?
	dodir /usr/share/a/dd; keepdir /var/lib/a/k; R keepdir $?
	doenvd x/f; newconfd x/f c; newinitd x/f i; newenvd x/f 99z; R doenvd $?
	doinfo man/p.1; R doinfo $?
	dosym f /usr/bin/flink; R dosym $?
	dosym /usr/share/a/dd /usr/share/a/dlink
	if [[ ${EAPI} != 7 ]]; then dosym -r /usr/share/a/dd /usr/share/a/deep/er/rlink; R dosym-r $?; fi
	fperms 0750 /usr/bin/f; R fperms $?
	nonfatal fperms 0750 /nothere; R fperms-bad $?
	fowners 0:0 /usr/bin/f; R fowners $?
	dodoc -r docdir; newdoc README NEWS
	nonfatal dodoc docdir; R dodoc-dir $?
	dodoc; R dodoc-noargs $?
	docinto ex; dodoc big; docinto /
	docompress /usr/share/a/comp; insinto /usr/share/a/comp; doins big; newins big skip
	docompress -x /usr/share/a/comp/skip
	einstalldocs; R einstalldocs $?
	nonfatal emake -f nofile; R emake $?
	ver_rs 1 _ 1.2.3 >> "${T}/rep"; ver_cut 2- 1.2.3_rc1 >> "${T}/rep"
	ver_test 1.2_alpha -lt 1.2; R ver_test $?
	insinto /report; doins "${T}/rep"
}
'''

def run(eapi, body=BODY, config=None, extra=(), label="helpers"):
    cfg = {"patches/dev-libs/a/u.patch": UPATCH} if config is None else config
    merge_case(f"{label} EAPI {eapi}", [["=dev-libs/a-1", "--color=n", "--quiet-build=n", *extra]],
               {"dev-libs/a-1": {"EAPI": eapi, "BODY": body}}, config=cfg)
    r = merge._RESULTS[-1]
    a, b = (r[s]["out"].splitlines() for s in ("portage", "portuale"))
    print("---- output diff")
    print("\n".join(difflib.unified_diff(a, b, lineterm="", n=1)))

for e in sys.argv[1:] or ["7", "8"]:
    run(e)
