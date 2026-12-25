"""g28: run programs of bin/ in the merge bed.

Portuale's dispatch-conf gets --auto. A step ["BIN", prog, args...] runs bin/<prog> (Portage, from a private copy whose cnf/ the case may
edit) and `sestante <prog>` (Portuale). "ROOT" and "REPO" in an argument or in the input are
replaced by the side's directories. run.stdin / run.env are set with the functions below.
"""
import os, sys, shutil, subprocess, atexit
sys.path.insert(0, "scenarios")
import merge as M
from merge import merge_case

C = "--color=n"
_G = os.path.join(M._T, f"g28src-{os.getpid()}")
os.makedirs(_G, exist_ok=True)
shutil.copytree(M.SOURCE + "/cnf", _G + "/cnf", dirs_exist_ok=True)
for n in ("bin", "lib"):
    if not os.path.exists(f"{_G}/{n}"):
        shutil.copytree(f"{M.SOURCE}/{n}", f"{_G}/{n}", symlinks=True)
open(_G + "/.portage_not_installed", "w").close()
atexit.register(shutil.rmtree, _G, True)
M.SOURCE = _G
NOISE = ("ld.so.conf", "/var/lib/portage/config", "preserved_libs_registry", "world_sets", "/etc/profile.env", "/etc/csh.env", "environment.d")


def run(self, argv):
    def sub(a):
        return a.replace("ROOT", self.root).replace("REPO", self.repo)
    env = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "HOME": self.dir + "/home", "TMPDIR": self.dir + "/tmp",
           "NOCOLOR": "1", "LANG": "C.UTF-8", "ROOT": self.root, "PORTAGE_USERNAME": "root", "PORTAGE_GRPNAME": "root",
           "PORTAGE_REPOSITORIES": f"[DEFAULT]\nmain-repo = test\n[test]\nlocation = {self.repo}\n"}
    env.update({k: sub(v) for k, v in run.env.items()})
    stdin = ""
    prog = None
    if argv[:2] == ["emerge", "BIN"]:
        argv, prog = argv[2:], argv[2]
    elif argv[:2] == ["emerge", "IN"]:
        stdin, argv = sub(argv[2]), argv[3:]
    argv = [sub(a) for a in argv]
    if self.who == "portage":
        env.update(PYTHONPATH=M.SOURCE + "/lib", PYTHONDONTWRITEBYTECODE="1", PYTHONWARNINGS="ignore")
        cmd = ["python3", os.path.join(M.SOURCE, "bin", argv[0]), *argv[1:]]
    else:
        if prog == "dispatch-conf" and "--list" not in argv:
            argv = [*argv, "--auto"]  # Portage applies its automatic rules without being asked
        if prog:
            cmd = [os.path.join(M.BIN, "sestante"), *argv]
        else:
            cmd = [os.path.join(M.BIN, argv[0]), *argv[1:]]
    q = subprocess.run(["unshare", "-rm", "sh", "-c", M.ISOLATE, "sh", self.conf + "/etc/portage", self.dir + "/vartmp", *cmd],
                       capture_output=True, text=True, errors="replace", env=env, timeout=120, input=stdin)
    return q.returncode, self.norm(q.stdout + q.stderr)


run.env = {}
M.Side.run = run

_p = print
def p(*a, **k):
    s = " ".join(map(str, a))
    if s.startswith("  ") and not s.startswith("      ") and any(n in s for n in NOISE):
        p.skip = True
        return
    if s.startswith("      port") and getattr(p, "skip", False):
        return
    p.skip = False
    _p(*a, **k)
M.print = p


_snap = M.Side.snapshot
def snapshot(self):
    """Portage's archive-dir is given as an absolute path: show its entries like Portuale's."""
    out = {}
    pre = "/etc/config-archive"
    for k, v in _snap(self).items():
        if k.startswith(pre + self.root):
            k = pre + k[len(pre + self.root):]
        elif k.startswith(pre + "/") and (pre + self.root).startswith(k):
            continue
        out[k] = v
    return out


M.Side.snapshot = snapshot


def writes(files):
    """A step that writes files below ROOT: {path: text | ("link", target) | None}."""
    def edit(root):
        for rel, text in files.items():
            path = root + rel
            os.makedirs(os.path.dirname(path), exist_ok=True)
            if os.path.lexists(path):
                os.unlink(path)
            if isinstance(text, tuple):
                os.symlink(text[1], path)
            elif text is not None:
                with open(path, "w") as f:
                    f.write(text)
    edit.__name__ = "write " + " ".join(files)
    return edit


def dconf(**over):
    """A step: the same dispatch-conf.conf for both (Portage reads its cnf/, Portuale ROOT/etc)."""
    def edit(root):
        with open(M.SOURCE.replace("/src-", "/src-") + "/cnf/dispatch-conf.conf") as f:
            lines = f.read().splitlines()
        o = {"archive-dir": "/etc/config-archive", **{k.replace("_", "-"): v for k, v in over.items()}}
        lines = [l for l in lines if l.split("=")[0] not in o] + [f"{k}={v}" for k, v in o.items()]
        os.makedirs(root + "/etc", exist_ok=True)
        with open(root + "/etc/dispatch-conf.conf", "w") as f:
            f.write("\n".join(lines) + "\n")
        # Portage's archive-dir is not relative to ROOT: give it the full path.
        if "merge-portage-" in root:
            with open(_G + "/cnf/dispatch-conf.conf", "w") as f:
                f.write("\n".join(lines).replace("=/etc/config-archive", "=" + root + "/etc/config-archive") + "\n")
    edit.__name__ = f"dispatch-conf.conf {over}"
    return edit
