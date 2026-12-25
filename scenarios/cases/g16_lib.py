import os, subprocess, sys, tempfile
sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0])
from both import *
from both import _playground, _captured, _record, _T

# portageq and ebuild of the build under test: Portuale picks the applet by name.
BIN = tempfile.mkdtemp(prefix="bin_", dir=_T)
for _n in ("emerge", "ebuild", "portageq"):
    os.symlink(os.path.realpath(EMERGE), os.path.join(BIN, _n))

def write(p, rel, text):
    f = os.path.join(p.eroot, rel)
    if os.path.isfile(os.path.dirname(f)):
        os.unlink(os.path.dirname(f))
    os.makedirs(os.path.dirname(f), exist_ok=True)
    if os.path.lexists(f) and os.path.islink(f):
        os.unlink(f)
    with open(f, "w") as h:
        h.write(text if text.endswith("\n") or not text else text + "\n")

REPO = "var/repositories/test_repo/"
PROF = REPO + "profiles/default/linux/x86/test_profile/"

def setup(files={}, links={}, **pg):
    p = _playground(pg)
    global REPO, PROF
    loc = os.path.relpath(p.settings.repositories["test_repo"].location, p.eroot) + "/"
    REPO, PROF = loc, loc + "profiles/default/linux/x86/test_profile/"
    for rel, text in files.items():
        write(p, rel.replace("@R/", REPO).replace("@P/", PROF), text)
    for rel, target in links.items():
        os.symlink(target, os.path.join(p.eroot, rel.replace("@R/", REPO).replace("@P/", PROF)))
    with _captured() as b:
        try:
            p.reload_config()
            p.load_error = None
        except Exception as e:
            p.load_error = e
    p.load_output = b.getvalue()
    if p.load_output or p.load_error:
        print("--- portage config load:", p.load_output[-2000:], repr(p.load_error) if p.load_error else "")
    return p

def env(p, extra={}):
    return {"PATH": os.environ["PATH"], "HOME": _T, "TMPDIR": _T, "NOCOLOR": "1",
            "PORTAGE_CONFIGROOT": p.eroot, "ROOT": p.eroot, "PORTAGE_RUNNING_ROOT": p.eroot,
            "PORTAGE_REPOSITORIES": p.settings["PORTAGE_REPOSITORIES"],
            "PORTAGE_TMPDIR": _T + "/ptmp", "PORTAGE_LOGDIR": "",
            "DISTDIR": p.distdir, "PKGDIR": p.pkgdir, **extra}

def q(p, *args, extra={}):
    r = subprocess.run([os.path.join(BIN, args[0]), *args[1:]], capture_output=True, text=True,
                       env=env(p, extra), timeout=60)
    _record(r.returncode, r.stdout + r.stderr, args)
    return r.returncode, r.stdout, r.stderr

def envvars(p, names, extra={}):
    for n in names:
        rc, o, e = q(p, "portageq", "envvar", n, extra=extra)
        a = p.settings.get(n)
        b = o.rstrip("\n")
        print(f"{n}: portage={a!r} portuale={b!r} rc={rc}" + ("" if (a or "") == b else "   <-- DIFF") + (("\n   err: " + e[-600:]) if e else ""))

def pretend(p, atoms, options={}, extra={}):
    print("=== run", atoms, options)
    try:
        with _captured() as b0:
            r = p.run(atoms, options=options)
        print("--- portage: success", r.success, "mergelist", r.mergelist)
        with _captured() as b:
            r.depgraph.display_problems()
        print((b0.getvalue() + b.getvalue())[-2500:])
    except Exception as e:
        print("--- portage raised", type(e).__name__, e)
    rc, o, e = q(p, "emerge", "--pretend", "--verbose", "--color=n",
                 *[k if v is True else f"{k}={v}" for k, v in options.items()], *atoms, extra=extra)
    print("--- portuale rc", rc)
    print((o + e)[-2500:])

# The playground loads Portage with a fixed environment: add variables to it.
EXTRA = {}
_orig_create_trees = portage.create_trees
def _create_trees(*a, **kw):
    if kw.get("env") is not None:
        kw["env"] = {**kw["env"], **EXTRA}
    return _orig_create_trees(*a, **kw)
portage.create_trees = _create_trees

def reload_with(p, extra):
    EXTRA.clear(); EXTRA.update(extra)
    with _captured() as b:
        p.reload_config()
    if b.getvalue():
        print("--- portage config load:", b.getvalue()[-1500:])
