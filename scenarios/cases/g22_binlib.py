"""Binary-package cases: build with one program, read with either."""
import atexit, hashlib, io, json, os, re, shlex, shutil, subprocess, sys, tarfile

from g22_lib import *

# These cases drive each side by hand: record Portuale's commands for run.py.
_runs = []
_side_run = merge.Side.run


def _recorded(self, argv):
    rc, out = _side_run(self, argv)
    if self.who == "portuale":
        print(f"[run {len(_runs)}] {shlex.join(argv)}")
        _runs.append({"argv": argv, "portuale": {"rc": rc, "out": out}})
    return rc, out


merge.Side.run = _recorded


@atexit.register
def _save():
    if _runs and os.environ.get("CMP_JSON"):
        with open(os.environ["CMP_JSON"], "w") as f:
            json.dump(_runs, f)


INSTALL = r'''src_install() {
	insinto /usr/share/a; echo hello > f; doins f
	dosym f /usr/share/a/link
	ln "${ED}"/usr/share/a/f "${ED}"/usr/share/a/hard || die
	keepdir /var/lib/a
	local long=$(printf 'n%.0s' {1..150}); echo x > "${long}"; doins "${long}"
	echo u > 'è ù'; doins 'è ù'
	dosym "/usr/share/a/$(printf 't%.0s' {1..120})" /usr/share/a/longlink
	cp f s; insopts -m4755; doins s; insopts -m0644
}
'''
EB = {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\n' + INSTALL}}
ARGS = ["--color=n", "--quiet-build=y"]


def make(who, make_conf="", ebuilds=EB):
    return merge.Side(who, ebuilds, make_conf, {})


def emerge(s, *args, tail=1200, show=True):
    rc, out = s.run(["emerge", *args, *ARGS])
    if show:
        out = "\n".join(l for l in out.splitlines() if l.strip() and "Jobs:" not in l and "Dependency res" not in l)
        print(f"  [{s.who}] emerge {' '.join(args)}: rc {rc}\n{out[-tail:]}")
    return rc, out


def pkgs(s):
    out = []
    for base, _, files in os.walk(s.dir + "/pkgdir"):
        out += [os.path.join(base, f) for f in files if f.endswith((".gpkg.tar", ".tbz2", ".xpak"))]
    return sorted(out)


def members(path):
    with tarfile.open(path) as t:
        return [(m.name, m.size) for m in t.getmembers()]


def install(reader, pkg, make_conf="", ebuilds=EB, index=None, tail=1500, show=True, args=("-K",)):
    """Install `pkg` with a fresh side of `reader`; returns (rc, output, side)."""
    s = make(reader, make_conf, ebuilds)
    os.makedirs(s.dir + "/pkgdir/dev-libs/a", exist_ok=True)
    dest = s.dir + "/pkgdir/dev-libs/a/" + os.path.basename(pkg)
    shutil.copy(pkg, dest)
    if index:
        shutil.copy(index, s.dir + "/pkgdir/Packages")
    rc, out = emerge(s, *args, "=dev-libs/a-1", tail=tail, show=show)
    return rc, out, s


def tree(s):
    return {k: v for k, v in s.snapshot().items() if k.startswith("/usr/share/a") or k.startswith("/var/lib/a")}
