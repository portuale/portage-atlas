"""merge.py with /var/log and /var/cache of each side kept from step to step (in <side>/vartmp/_log,_cache)."""
import os, sys
sys.path.insert(0, "scenarios")
import merge
from merge import merge_case

merge.ISOLATE = ('mount --bind "$1" /etc/portage && mount --bind "$2" /var/tmp && '
                 'for d in /var/db /var/lib/portage; do mount -t tmpfs none $d || exit 1; done && '
                 'mkdir -p /var/tmp/_log /var/tmp/_cache && mount --bind /var/tmp/_log /var/log && '
                 'mount --bind /var/tmp/_cache /var/cache && mkdir /var/db/pkg && shift 2 && exec "$@"')

def side(root):
    return os.path.dirname(root)

def who(root):
    return "portage " if "merge-portage-" in root else "portuale"

def showlogs(root):
    base = side(root) + "/vartmp/_log"
    print(f"--- {who(root)} /var/log:")
    for d, _, files in sorted(os.walk(base)):
        for f in sorted(files):
            p = os.path.join(d, f)
            print("  *", p[len(base):], os.path.getsize(p))

def cat(*rels):
    def show(root):
        for rel in rels:
            p = side(root) + "/vartmp/" + rel
            print(f"--- {who(root)} {rel}:")
            try:
                data = open(p, "rb").read()
                if p.endswith(".gz"):
                    import gzip
                    data = gzip.decompress(data)
                print(data.decode(errors="replace").replace(side(root), "@")[-3000:])
            except OSError as e:
                print("  (absent)", e.strerror)
    show.__name__ = "cat_" + "_".join(os.path.basename(r) for r in rels)
    return show

def pkg(body="", **kw):
    return {"BODY": 'S="${WORKDIR}"\n' + body, **kw}

INST = 'src_install() { insinto /usr/share/${PN}; echo ${PVR} > x || die; doins x; }'

_real_write = merge._write
def unset_logdir():
    """Drop the bed's PORTAGE_LOGDIR="" line: the variable is unset, as on a stock system."""
    merge._write = lambda p, t: _real_write(p, t.replace('PORTAGE_LOGDIR=""\n', "") if p.endswith("make.conf") else t)

def rootlogs(root):
    base = root + "/var/log"
    print(f"--- {who(root)} ROOT/var/log:")
    for d, _, files in sorted(os.walk(base)):
        for f in sorted(files):
            p = os.path.join(d, f)
            print("  *", p[len(base):], os.path.getsize(p))

# The ROOT comparison leaves /var/log out: name its files after each command, for run.py.
_side_run = merge.Side.run

def _with_log_names(self, argv):
    rc, out = _side_run(self, argv)
    base = self.dir + "/vartmp/_log"
    names = sorted(os.path.relpath(os.path.join(d, f), base) for d, _, fs in os.walk(base) for f in fs)
    return rc, out + "\n[bed] /var/log: " + " ".join(names) + "\n"

merge.Side.run = _with_log_names
