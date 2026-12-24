"""Where pkg_preinst / pkg_postinst messages show up, with two packages and a postinst that dies."""
import sys, re; sys.path.insert(0, "scenarios"); from merge import *
import merge, subprocess, types
# Own copy of the bed's run(), with stderr joined to stdout, to see the real order.
_run = subprocess.run
def joined(cmd, **kw):
    if kw.pop("capture_output", False):
        kw.update(stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    q = _run(cmd, **kw)
    return types.SimpleNamespace(returncode=q.returncode, stdout=q.stdout, stderr="")
merge.subprocess = types.SimpleNamespace(run=joined)
def pkg(n, extra=""):
    return {"BODY": 'S="${WORKDIR}"\nsrc_install() { dodir /usr/share/%s; }\n'
            'pkg_preinst() { einfo "info preinst %s"; echo echo-preinst-%s; ewarn "warn preinst %s"; }\n'
            'pkg_postinst() { einfo "info postinst %s"; echo echo-postinst-%s; ebegin "work %s"; eend 0; %s; }\n' % (n, n, n, n, n, n, n, extra or ":")}
E = {"dev-libs/a-1": pkg("a"), "dev-libs/b-1": pkg("b")}
merge_case("two packages", [["=dev-libs/a-1", "=dev-libs/b-1", "--color=n"]], E)
merge_case("two packages quiet-build=n", [["=dev-libs/a-1", "=dev-libs/b-1", "--color=n", "--quiet-build=n"]], E)
merge_case("PORTAGE_ELOG_SYSTEM empty", [["=dev-libs/a-1", "--color=n"]], E, make_conf='PORTAGE_ELOG_SYSTEM=""\n')
merge_case("postinst dies", [["=dev-libs/a-1", "=dev-libs/b-1", "--color=n"]], {"dev-libs/a-1": pkg("a", 'die "boom"'), "dev-libs/b-1": pkg("b")})
