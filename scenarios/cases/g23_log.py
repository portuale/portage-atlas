import sys, os, gzip; from g23_lib import *
def logs(root):
    who = "portage " if "merge-portage-" in root else "portuale"
    base = os.path.dirname(root) + "/logs"
    out = []
    for d, _, files in os.walk(base):
        for f in files:
            p = os.path.join(d, f); rel = os.path.relpath(p, base)
            data = (gzip.open(p) if f.endswith(".gz") else open(p, "rb")).read().decode(errors="replace")
            import re
            rel = re.sub(r"\d{8}-\d{6}", "DATE", rel)
            marks = [l for l in data.split("\n") if "@@" in l or l.startswith(("LOG:", "WARN:", "ERROR:", "INFO:", "QA:"))]
            out.append("%s %o%s\n        %s" % (rel, os.stat(p).st_mode & 0o7777, "" if len(data) else " EMPTY", " | ".join(marks)[:900]))
    print("  [%s] %s" % (who, "\n      ".join(sorted(out)) or "no logs"))
BODY = r'''S="${WORKDIR}"
pkg_pretend() { elog "@@ e-pretend"; }
pkg_setup() { ewarn "@@ e-setup"; }
src_compile() { echo "@@ compile-out"; echo "@@ compile-err" >&2; einfo "@@ e-info"; eqawarn "@@ e-qa"; }
src_install() { eerror "@@ e-install"; insinto /usr/s; echo x >x; doins x; }
pkg_preinst() { elog "@@ e-preinst"; }
pkg_postinst() { elog "@@ e-postinst"; echo "@@ plain-postinst"; }
pkg_prerm() { ewarn "@@ e-prerm"; }
pkg_postrm() { elog "@@ e-postrm"; }'''
LD = 'PORTAGE_LOGDIR="SIDE/logs"\n'
def go(name, mc, steps=1):
    st = [["=dev-libs/a-1", "--color=n"], logs]
    if steps == 2: st += [["--unmerge", "dev-libs/a", "--color=n"], logs]
    # SIDE is replaced in argv only, so pass the directory through the environment
    merge_case(name, st, {"dev-libs/a-1": {"BODY": BODY}}, make_conf=mc)
import merge as M
_init = M.Side.__init__
def init(self, *a):
    _init(self, *a)
    p = self.conf + "/etc/portage/make.conf"
    t = open(p).read().replace("SIDE", self.dir); open(p, "w").write(t)
M.Side.__init__ = init
A = sys.argv[1:]
for n, mc, s in [("logdir", LD, 2),
    ("logdir split-log compress", LD + 'FEATURES="${FEATURES} split-log compress-build-logs"\n', 1),
    ("elog save", LD + 'PORTAGE_ELOG_SYSTEM="save"\nPORTAGE_ELOG_CLASSES="*"\n', 2),
    ("elog save_summary split-elog", LD + 'PORTAGE_ELOG_SYSTEM="save_summary save"\nFEATURES="${FEATURES} split-elog"\n', 1),
    ("elog echo only warn", 'PORTAGE_ELOG_SYSTEM="echo"\nPORTAGE_ELOG_CLASSES="warn"\n', 1)]:
    if not A or n in A: go(n, mc, s)
