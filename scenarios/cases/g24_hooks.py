"""Repository QA checks, bashrc hooks, chmod-lite after unpack, ver_replacing."""
import sys, os, re, types, subprocess; sys.path.insert(0, "scenarios"); from merge import *
import merge
_run = subprocess.run
def joined(cmd, **kw):
    if kw.pop("capture_output", False):
        kw.update(stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    q = _run(cmd, **kw)
    return types.SimpleNamespace(returncode=q.returncode, stdout=q.stdout, stderr="")
merge.subprocess = types.SimpleNamespace(run=joined)

def qa(root):
    repo = os.path.dirname(root) + "/repo/metadata"
    for d, body in (("install-qa-check.d", 'eqawarn "QA Notice: repo install check ran in ${PN}"'),
                    ("preinst-qa-check.d", 'ewarn "repo preinst check"'),
                    ("postinst-qa-check.d", 'ewarn "repo postinst check"')):
        os.makedirs(f"{repo}/{d}", exist_ok=True)
        open(f"{repo}/{d}/50test", "w").write(body + "\n")

S = 'S="${WORKDIR}"\nsrc_install() { dodir /usr/share/a; }\n'
merge_case("repo qa checks", [qa, ["=dev-libs/a-1", "--color=n"]], {"dev-libs/a-1": {"BODY": S}})
merge_case("bashrc hooks", [["=dev-libs/a-1", "--color=n"]], {"dev-libs/a-1": {"BODY": S}},
           config={"bashrc": 'post_src_install() { einfo "hook ${EBUILD_PHASE}"; }\npre_pkg_postinst() { ewarn "hook pre postinst"; }\n'})

UN = r'''
S="${WORKDIR}/s"
src_unpack() {
	mkdir -p in/s/d in/s/ro && cd in
	echo x > s/suid; chmod 4700 s/suid; echo x > s/none; chmod 000 s/none; echo x > s/ww; chmod 666 s/ww
	chmod 700 s/d; echo y > s/ro/f; chmod 500 s/ro; ln -s /etc/passwd s/abs; ln -s none s/rel; chmod 2775 s
	tar cf ../a.tar s || die; chmod u+w s/ro; cd .. && rm -rf in
	unpack ./a.tar
}
src_install() { dodir /report; ( cd "${WORKDIR}" && find . -printf '%M %p\n' | sort -k2 ) > "${ED}/report/perms"; }
'''
for e in ("7", "8"):
    merge_case(f"unpack perms EAPI {e}", [["=dev-libs/a-1", "--color=n"]], {"dev-libs/a-1": {"EAPI": e, "BODY": UN}}, show=["/report/perms"])

def vr(pv, slot="0"):
    body = S + "".join(f'pkg_{p}() {{ echo "{pv} {p} replacing=[${{REPLACING_VERSIONS-unset}}] by=[${{REPLACED_BY_VERSION-unset}}] $(ver_replacing -lt 2; echo $?)" >> "${{EROOT}}/log"; }}\n'
                       for p in ("pretend", "setup", "preinst", "postinst", "prerm", "postrm"))
    return {"BODY": body, "EAPI": "9"}
def body9(pv):
    d = vr(pv)
    return d
U = lambda a: [a, "--color=n"]
merge_case("ver_replacing EAPI 9", [U("=dev-libs/a-1"), U("=dev-libs/a-2"), U("=dev-libs/a-2"), U("=dev-libs/a-1"), ["--unmerge", "dev-libs/a", "--color=n"]],
           {"dev-libs/a-1": body9("1"), "dev-libs/a-2": body9("2")}, show=["/log"])
