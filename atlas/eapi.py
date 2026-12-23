"""EAPI truth tables, produced by running Portage's own code."""
import os
import subprocess
import sys

EAPIS = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "9-pre1", "10-pre"]
NONE, UNSUPPORTED = "None", "unsupported"
COLUMNS = EAPIS + [NONE, UNSUPPORTED]


def python_table(root):
    code = (
        "import json,ast,portage.eapi as e,portage\n"
        "cols=%r\n"
        "val={'None':None,'unsupported':'99'}\n"
        "t={c:e._get_eapi_attrs(val.get(c,c))._asdict() for c in cols}\n"
        "sup={c:bool(portage.eapi_is_supported(val.get(c,c))) for c in cols}\n"
        "fn={}\n"
        "for n in ast.parse(open(e.__file__).read()).body:\n"
        "  if isinstance(n,ast.FunctionDef) and n.name.startswith('eapi_'):\n"
        "    fn[n.name]=n.body[-1].value.attr\n"
        "print(json.dumps([t,sup,fn,sorted(portage._deprecated_eapis)]))\n" % (COLUMNS,))
    import json
    env = dict(os.environ, PYTHONPATH=os.path.join(root, "lib"), PYTHONDONTWRITEBYTECODE="1")
    out = subprocess.run([sys.executable, "-W", "ignore", "-c", code], env=env,
                         capture_output=True, text=True, check=True).stdout
    table, supported, funcs, deprecated = json.loads(out)
    attrs = {a: {c: table[c][a] for c in COLUMNS} for a in table["0"]}
    preds = {f: attrs[a] for f, a in funcs.items()}
    preds["eapi_is_supported"] = supported
    return attrs, preds, funcs, deprecated


def shell_table(root):
    script = (
        'source "$1/bin/eapi.sh"; shift\n'
        "for f in $(compgen -A function ___eapi_); do for e; do\n"
        '  if EAPI=$e "$f"; then r=1; else r=0; fi; echo "$f $e $r"\n'
        "done; done")
    cols = [c for c in COLUMNS if c != NONE]
    out = subprocess.run(["bash", "-c", script, "x", root] + [c if c != UNSUPPORTED else "99" for c in cols],
                         capture_output=True, text=True, check=True).stdout
    t = {}
    for line in out.splitlines():
        f, e, r = line.split()
        t.setdefault(f, {c: None for c in COLUMNS})[UNSUPPORTED if e == "99" else e] = r == "1"
    return t
