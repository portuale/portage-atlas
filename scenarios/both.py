"""Run one scenario with Portage (ResolverPlayground) and with a Portuale build.

A case in scenarios/cases/ calls case(); run it through scenarios/run.py, or alone from the repo root:
    PYTHONPATH=.cache/src-327efffc9900/lib python3 -B -W ignore scenarios/cases/X.py
PORTUALE_EMERGE names the `emerge` to test (a link to the portuale binary).
CMP_JSON names a file that receives Portuale's result of every run.
"""
import contextlib, io, json, os, shlex, subprocess, tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
_WORK = os.path.join(os.path.dirname(_HERE), "work", "cmp")
_T = os.path.join(_WORK, "tmp")
os.makedirs(_T + "/gnupg", mode=0o700, exist_ok=True)
os.environ["TMPDIR"] = tempfile.tempdir = _T
os.environ.setdefault("PORTAGE_GNUPGHOME", _T + "/gnupg")

import portage.util
from portage.tests.resolver.ResolverPlayground import ResolverPlayground
from _emerge.create_depgraph_params import create_depgraph_params
from _emerge.depgraph import resume_depgraph
from _emerge.Package import Package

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
        if isinstance(v, list):
            out += [f"{k}={x}" for x in v]
        else:
            out.append(k if v is True else f"{k}={v}")
    return out


def _playground(playground):
    conf = dict(playground.get("user_config", {}))
    conf["make.conf"] = ('BINPKG_FORMAT="xpak"', *conf.get("make.conf", ()))
    playground["user_config"] = conf
    return ResolverPlayground(**playground)


def _portuale(p, args, root=None):
    """Run Portuale on the playground, print the end of its output and record the result."""
    env = {"PATH": os.environ["PATH"], "HOME": _T, "TMPDIR": _T, "NOCOLOR": "1",
           "PORTAGE_CONFIGROOT": p.eroot, "ROOT": root or p.eroot, "PORTAGE_RUNNING_ROOT": p.eroot,
           "PORTAGE_REPOSITORIES": p.settings["PORTAGE_REPOSITORIES"],
           "PORTAGE_TMPDIR": _T + "/ptmp", "PORTAGE_LOGDIR": "",
           "DISTDIR": p.distdir, "PKGDIR": p.pkgdir}
    q = subprocess.run([EMERGE, *args], capture_output=True, text=True, env=env, timeout=120)
    print("--- portuale: rc", q.returncode)
    _record(q.returncode, q.stdout + q.stderr, ["emerge", *args])
    print((q.stdout + q.stderr)[-4000:])


def _record(rc, out, cmd):
    """Keep one result of Portuale for scenarios/run.py; the log line "[run N]" is its index."""
    cmd = shlex.join(cmd)
    print(f"[run {len(_RESULTS)}] {cmd}")
    _RESULTS.append({"rc": rc, "out": out, "cmd": cmd})
    if os.environ.get("CMP_JSON"):
        with open(os.environ["CMP_JSON"], "w") as f:
            json.dump(_RESULTS, f)


def case(runs, **playground):
    """Run every (atoms, options) pair with both programs.

    {PKGDIR} and {REPO} in an atom stand for directories of the playground.
    """
    p = _playground(playground)
    try:
        for atoms, options in runs:
            if any("{" in a for a in atoms):
                sub = {"PKGDIR": p.pkgdir, "REPO": p.settings.repositories["test_repo"].location}
                atoms = [a.format(**sub) for a in atoms]
            print("=== run", atoms, options)
            try:
                with _captured() as buf0:
                    r = p.run(atoms, options=options)
                print("--- portage: success", r.success, "mergelist", r.mergelist)
                for name in ("use_changes", "unstable_keywords", "slot_collision_solutions",
                             "unsatisfied_deps", "circular_dependency_solutions", "needed_p_mask_changes"):
                    if getattr(r, name, None):
                        print("   ", name, getattr(r, name))
                with _captured() as buf:
                    r.depgraph.display_problems()
                print((buf0.getvalue() + buf.getvalue())[-3000:])
            except Exception as e:
                print("--- portage raised", type(e).__name__, e)
            _portuale(p, ["--pretend", "--verbose", "--color=n", *_flags(options), *atoms])
    finally:
        p.cleanup()


def resume(pkgs, options={}, favorites=(), label="", **playground):
    """Resume a saved merge list: Portage's resume_depgraph(), then `emerge --resume --pretend`.

    G8_SHOW=1 adds --verbose for Portage and prints its list.
    """
    p = _playground(playground)
    try:
        res = {"mergelist": [["ebuild", p.eroot, c, "merge"] for c in pkgs],
               "favorites": list(favorites), "myopts": {}}
        show = os.environ.get("G8_SHOW")
        opts = {"--resume": True, "--pretend": True, **({"--verbose": True} if show else {}), **options}
        print("=== resume", label, pkgs, options, list(favorites))
        pm = dict(res, mergelist=[list(x) for x in res["mergelist"]])
        if "--skipfirst" in options:
            del pm["mergelist"][0]
        try:
            with _captured() as buf:
                ok, dg, dropped = resume_depgraph(p.settings, p.trees, {"resume": pm}, opts,
                                                  create_depgraph_params(opts, "resume"), None)
                tasks = [f"{t.cpv}::{t.repo}" for t in dg.altlist()
                         if isinstance(t, Package) and t.operation == "merge"] if ok else None
                if ok and show:
                    dg.display(dg.altlist())
                if not ok:
                    dg.display_problems()
            print("--- portage: success", ok, "tasks", tasks, "dropped", [str(k.cpv) for k in dropped])
            print(buf.getvalue()[-1500:])
        except Exception as e:
            print("--- portage raised", type(e).__name__, str(e)[:500])
        d = p.eroot + "var/cache/edb"
        os.makedirs(d, exist_ok=True)
        with open(d + "/mtimedb", "w") as f:
            json.dump({"resume": res}, f)
        _portuale(p, ["--resume", "--pretend", "--verbose", "--color=n", *_flags(options)])
    finally:
        p.cleanup()
