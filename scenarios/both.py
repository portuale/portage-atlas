"""Run one scenario with Portage (ResolverPlayground) and with a Portuale build.

A case in scenarios/cases/ calls case(); run it through scenarios/run.py, or alone from the repo root:
    PYTHONPATH=.cache/src-327efffc9900/lib python3 -B -W ignore scenarios/cases/X.py
PORTUALE_EMERGE names the `emerge` to test (a link to the portuale binary).
CMP_JSON names a file that receives Portuale's result of every run.
"""
import contextlib, io, json, os, subprocess, tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
_WORK = os.path.join(os.path.dirname(_HERE), "work", "cmp")
_T = os.path.join(_WORK, "tmp")
os.makedirs(_T + "/gnupg", mode=0o700, exist_ok=True)
os.environ["TMPDIR"] = tempfile.tempdir = _T
os.environ.setdefault("PORTAGE_GNUPGHOME", _T + "/gnupg")

import portage.util
from portage.tests.resolver.ResolverPlayground import ResolverPlayground

EMERGE = os.environ.get("PORTUALE_EMERGE") or os.path.join(_WORK, "target/release/emerge")
_RESULTS = []


@contextlib.contextmanager
def _captured():
    buf = io.StringIO()
    old, portage.util.noiselimit = portage.util.noiselimit, 0
    try:
        with contextlib.redirect_stderr(buf), contextlib.redirect_stdout(buf):
            yield buf
    finally:
        portage.util.noiselimit = old


def _flags(options):
    out = []
    for k, v in options.items():
        out.append(k if v is True else f"{k}={v}")
    return out


def case(runs, **playground):
    conf = dict(playground.get("user_config", {}))
    conf["make.conf"] = ('BINPKG_FORMAT="xpak"', *conf.get("make.conf", ()))
    playground["user_config"] = conf
    p = ResolverPlayground(**playground)
    try:
        for atoms, options in runs:
            print("=== run", atoms, options)
            r = p.run(atoms, options=options)
            print("--- portage: success", r.success, "mergelist", r.mergelist)
            for name in ("use_changes", "unstable_keywords", "slot_collision_solutions",
                         "unsatisfied_deps", "circular_dependency_solutions", "needed_p_mask_changes"):
                if getattr(r, name, None):
                    print("   ", name, getattr(r, name))
            with _captured() as buf:
                r.depgraph.display_problems()
            print(buf.getvalue()[-3000:])
            env = {"PATH": os.environ["PATH"], "HOME": _T, "TMPDIR": _T, "NOCOLOR": "1",
                   "PORTAGE_CONFIGROOT": p.eroot, "ROOT": p.eroot, "PORTAGE_RUNNING_ROOT": p.eroot,
                   "PORTAGE_REPOSITORIES": p.settings["PORTAGE_REPOSITORIES"],
                   "PORTAGE_TMPDIR": _T + "/ptmp", "PORTAGE_LOGDIR": "",
                   "DISTDIR": p.distdir, "PKGDIR": p.pkgdir}
            q = subprocess.run([EMERGE, "--pretend", "--verbose", "--color=n", *_flags(options), *atoms],
                               capture_output=True, text=True, env=env, timeout=120)
            print("--- portuale: rc", q.returncode, _flags(options))
            print((q.stdout + q.stderr)[-4000:])
            _RESULTS.append({"rc": q.returncode, "out": q.stdout + q.stderr})
            if os.environ.get("CMP_JSON"):
                with open(os.environ["CMP_JSON"], "w") as f:
                    json.dump(_RESULTS, f)
    finally:
        p.cleanup()
