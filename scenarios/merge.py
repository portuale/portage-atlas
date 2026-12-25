"""Real merges with Portage (the pinned source) and with a Portuale build, each into its own ROOT.

A case in scenarios/cases/ calls merge_case(); run it from the repo root:
    python3 -B scenarios/cases/X.py
PORTUALE_EMERGE names the `emerge` to test. Both run unprivileged inside `unshare -rm`: the
caller is root in a user namespace, the case's configuration is mounted on /etc/portage and
the host's installed-package database is hidden; each side keeps its own /var/tmp. After every step the two ROOTs are compared:
files (type, mode, content), the installed-package database and /var/lib/portage.
CMP_JSON names a file that receives both sides of every step.
"""
import bz2, hashlib, json, os, re, shlex, shutil, stat, subprocess, tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
_ATLAS = os.path.dirname(_HERE)
_WORK = os.path.join(_ATLAS, "work", "cmp")
_T = os.path.join(_WORK, "tmp")
with open(os.path.join(_ATLAS, "atlas", "build.py")) as f:
    COMMIT = re.search(r'^COMMIT = "([0-9a-f]+)"', f.read(), re.M)[1]
SOURCE = os.path.join(_ATLAS, ".cache", "src-" + COMMIT[:12])
EMERGE = os.path.abspath(os.environ.get("PORTUALE_EMERGE") or os.path.join(_WORK, "target/release/emerge"))
FEATURES = ("-sandbox -usersandbox -userpriv -userfetch -usersync -pid-sandbox -network-sandbox "
            "-ipc-sandbox -news -mount-sandbox unprivileged")
_RESULTS = []
os.makedirs(_T, exist_ok=True)
# The programs of the build under test: Portuale picks the applet by the name it is called with.
BIN = tempfile.mkdtemp(prefix="bin_", dir=_T)
for _n in ("emerge", "ebuild", "portageq", "emaint"):
    os.symlink(os.path.realpath(EMERGE), os.path.join(BIN, _n))
# quickpkg and friends live in a binary of their own.
os.symlink(os.path.join(os.path.dirname(os.path.realpath(EMERGE)), "sestante"), os.path.join(BIN, "sestante"))
# Caches, logs and scratch directories of the programs themselves.
IGNORE = ("/var/cache", "/var/log", "/var/tmp", "/tmp")
# $1 is the configuration directory, $2 the side's own /var/tmp, the rest is the command.
ISOLATE = ('mount --bind "$1" /etc/portage && mount --bind "$2" /var/tmp && '
           'for d in /var/db /var/lib/portage /var/cache /var/log; do mount -t tmpfs none $d || exit 1; done && '
           'mkdir /var/db/pkg && shift 2 && exec "$@"')


def _write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text if not text or text.endswith("\n") else text + "\n")


def _ebuild(spec):
    """An ebuild from a dict of variables; the key BODY holds shell functions."""
    spec = {"EAPI": "8", "SLOT": "0", "KEYWORDS": "x86", "LICENSE": "", "DESCRIPTION": "x", **spec}
    body = spec.pop("BODY", "")
    return "".join(f'{k}="{v}"\n' for k, v in spec.items()) + body + "\n"


class Side:
    def __init__(self, who, ebuilds, make_conf, config):
        self.who = who
        self.dir = tempfile.mkdtemp(prefix=f"merge-{who}-", dir=_T)
        d = self.dir
        self.root, self.repo, self.conf = d + "/root", d + "/repo", d + "/conf"
        for name, files in (("root", ()), ("tmp", ()), ("pkgdir", ()), ("distdir", ()), ("home", ()), ("vartmp", ())):
            os.makedirs(f"{d}/{name}", exist_ok=True)
        _write(self.repo + "/profiles/repo_name", "test")
        _write(self.repo + "/metadata/layout.conf", "masters =\nthin-manifests = true")
        cats = set()
        for cpv, spec in ebuilds.items():
            cat, pf = cpv.split("/")
            cats.add(cat)
            pn = re.match(r"(.+?)-\d", pf)[1]
            _write(f"{self.repo}/{cat}/{pn}/{pf}.ebuild", _ebuild(spec))
        _write(self.repo + "/profiles/categories", "\n".join(sorted(cats)))
        _write(self.repo + "/profiles/p/make.defaults", 'ARCH="x86"\nACCEPT_KEYWORDS="x86"')
        _write(self.repo + "/profiles/p/eapi", "8")
        _write(self.repo + "/profiles/arch.list", "x86")
        _write(self.conf + "/etc/portage/make.conf",
               f'FEATURES="{FEATURES}"\nPKGDIR="{d}/pkgdir"\nDISTDIR="{d}/distdir"\nPORTAGE_TMPDIR="{d}/tmp"\n'
               f'PORTAGE_LOGDIR=""\nCLEAN_DELAY="0"\nEMERGE_WARNING_DELAY="0"\n'
               # Nothing leaves the machine: a case that downloads serves the files itself.
               f'GENTOO_MIRRORS=""\nPORTAGE_BINHOST=""\n' + make_conf)
        os.symlink(self.repo + "/profiles/p", self.conf + "/etc/portage/make.profile")
        for rel, text in config.items():
            _write(f"{self.conf}/etc/portage/{rel}", text)

    def run(self, argv):
        env = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "HOME": self.dir + "/home", "TMPDIR": self.dir + "/tmp",
               "NOCOLOR": "1", "LANG": "C.UTF-8", "ROOT": self.root,
               "PORTAGE_USERNAME": "root", "PORTAGE_GRPNAME": "root",
               "PORTAGE_REPOSITORIES": f"[DEFAULT]\nmain-repo = test\n[test]\nlocation = {self.repo}\n"}
        if self.who == "portage":
            env.update(PYTHONPATH=SOURCE + "/lib", PYTHONDONTWRITEBYTECODE="1", PYTHONWARNINGS="ignore")
            cmd = ["python3", os.path.join(SOURCE, "bin", argv[0])]
        else:
            cmd = [os.path.join(BIN, argv[0])]
        q = subprocess.run(["unshare", "-rm", "sh", "-c", ISOLATE, "sh", self.conf + "/etc/portage", self.dir + "/vartmp", *cmd, *argv[1:]],
                           capture_output=True, text=True,
                           errors="replace", env=env, timeout=300)
        return q.returncode, self.norm(q.stdout + q.stderr)

    def norm(self, text):
        return text.replace(self.dir, "@")

    def snapshot(self):
        """path -> one line that describes it."""
        out = {}
        for base, dirs, files in os.walk(self.root):
            for name in dirs + files:
                p = os.path.join(base, name)
                rel = p[len(self.root):]
                if any(rel == x or rel.startswith(x + "/") for x in IGNORE):
                    continue
                st = os.lstat(p)
                mode = oct(stat.S_IMODE(st.st_mode))
                if stat.S_ISLNK(st.st_mode):
                    out[rel] = "link -> " + self.norm(os.readlink(p))
                elif stat.S_ISDIR(st.st_mode):
                    out[rel] = "dir " + mode
                elif stat.S_ISREG(st.st_mode):
                    out[rel] = f"file {mode} " + self._content(rel, p)
                else:
                    out[rel] = "special " + mode
        return out

    def _content(self, rel, path):
        with open(path, "rb") as f:
            data = f.read()
        vdb = rel.startswith("/var/db/pkg/") or rel.startswith("/var/lib/portage/")
        if rel.endswith(".bz2") and vdb:
            return f"({'non-empty' if bz2.decompress(data) else 'empty'} environment)"
        if vdb and len(data) < 4000:
            text = self.norm(data.decode(errors="replace"))
            name = rel.rsplit("/", 1)[-1]
            if name == "CONTENTS":
                text = re.sub(r"^((?:obj|sym) .*?) \d+$", r"\1 MTIME", text, flags=re.M)
                text = "\n".join(sorted(text.splitlines()))
            elif name in ("BUILD_TIME", "COUNTER", "BINPKGMD5"):
                return name
            text = re.sub(r'("timestamp": )\d+', r"\1T", text)
            text = re.sub(r"^(BUILD_TIME=|COUNTER=|#dir_mtime=)\d+$", r"\1N", text, flags=re.M)
            return repr(text)
        if data[:4] == b"\x7fELF":
            return "elf"
        return hashlib.sha1(data).hexdigest()[:10] if len(data) > 2000 else repr(self.norm(data.decode(errors="replace")))


def merge_case(label, steps, ebuilds, make_conf="", config={}, show=()):
    """Run the steps on both sides and print what differs after each one.

    A step is a list of arguments for emerge (a first word "ebuild" or "portageq" picks that
    program), or a function called with the ROOT to change files by hand.
    show: paths of ROOT whose line is printed for both sides after every step.
    """
    print("########", label)
    sides = [Side(w, ebuilds, make_conf, config) for w in ("portage", "portuale")]
    for n, step in enumerate(steps):
        if callable(step):
            print(f"=== step {n}: edit ROOT ({step.__name__})")
            for s in sides:
                step(s.root)
            continue
        argv = step if step[0] in ("ebuild", "portageq") else ["emerge", *step]
        print(f"=== step {n} [run {len(_RESULTS)}] {shlex.join(argv)}")
        results = []
        for s in sides:
            rc, out = s.run(argv)
            results.append({"rc": rc, "out": out, "files": s.snapshot()})
            print(f"--- {s.who}: rc {rc}\n{out[-2500:]}")
        a, b = (r["files"] for r in results)
        diff = [p for p in sorted(set(a) | set(b)) if a.get(p) != b.get(p)]
        print(f"--- ROOT: {len(diff)} paths differ")
        for p in diff[:60]:
            print(f"  {p}\n      portage:  {a.get(p, '(absent)')[:300]}\n      portuale: {b.get(p, '(absent)')[:300]}")
        for p in show:
            print(f"  show {p}: portage={a.get(p, '(absent)')[:200]} | portuale={b.get(p, '(absent)')[:200]}")
        _RESULTS.append({"label": label, "argv": argv, "step": n, "portage": results[0], "portuale": results[1], "differ": diff})
        if os.environ.get("CMP_JSON"):
            with open(os.environ["CMP_JSON"], "w") as f:
                json.dump(_RESULTS, f)
    for s in sides:
        shutil.rmtree(s.dir, ignore_errors=True)
