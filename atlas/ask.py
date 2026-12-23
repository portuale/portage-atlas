"""Read the atlas.

    python -m atlas.ask func NAME            card, forks with EAPI and reasons, calls, exits
    python -m atlas.ask callers NAME         who calls it, and under which condition
    python -m atlas.ask eapi E1 E2           forks that go differently in the two EAPIs
    python -m atlas.ask flow NAME            what callers pass as the EAPI
    python -m atlas.ask bug N                every place tied to a bug
    python -m atlas.ask dot NAME             control-flow graph for Graphviz
    python -m atlas.ask suspects             suspected defects

Set ATLAS_DB=portuale.db to ask the same about Portuale.
"""
import collections
import json
import os
import sqlite3
import sys

from .build import DB


def main():
    db = sqlite3.connect(os.environ.get("ATLAS_DB", DB))
    q = lambda s, *a: db.execute(s, a).fetchall()  # noqa: E731

    def find(name):
        r = q("select id from func where id=?", name) or q("select id from func where qual=?", name) or \
            q("select id from func where id like ? order by id", f"%{name}") or \
            q("select id from func where id like ? order by id", f"%{name}%")
        if len(r) != 1:
            print(f"{len(r)} functions match {name!r}", *[x[0] for x in r[:30]], sep="\n  ")
            sys.exit(1)
        return r[0][0]

    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    cmd, a = sys.argv[1], sys.argv[2:]
    if cmd == "func":
        f = find(a[0])
        path, l, e, params, guards = q("select path, line, end, params, def_guards from func where id=?", f)[0]
        print(f"{f}\n  {path}:{l}-{e} params {params}")
        if guards != "[]":
            print("  defined only under a condition:", guards)
        for p, st, js in q("select purpose, status, json from card where func=?", f):
            print(f"  {p}  [{st}]\n  EAPI: {json.loads(js).get('eapi')}")
        for b, o, k, ln, c, arms, g in q("select id, ord, kind, line, cond, arms, guards from branch where func=? order by ord", f):
            print(f"{'  ' * (1 + len(json.loads(g)))}#{o} {ln} {k}: {c}")
            pad = "  " * (3 + len(json.loads(g)))
            m = collections.defaultdict(list)
            for ea, v in q("select eapi, outcome from branch_eapi where branch=?", b):
                m[v].append(ea)
            for v, x in m.items():
                print(f"{pad}EAPI {', '.join(x)}: {v}")
            for why, t, ref, quote in q("select reason, source, ref, quote from reason where branch=?", b):
                print(f"{pad}why: {why or 'unknown'}" + (f" [{t} {ref}: “{quote}”]" if t != "unknown" else ""))
        print("  exits:", *[f"{x[0]} {x[1]} {x[2]}" for x in q("select line, kind, text from exit where func=? order by line", f)], sep="\n    ")
        print("  calls:", *[f"{x[0]} {x[1]} ({x[2]})" for x in q("select distinct line, callee, how from call where func=? and callee is not null "
                                                                "and kind != 'defines' order by line", f)], sep="\n    ")
    elif cmd == "callers":
        f = find(a[0])
        for r in q("select c.func, c.line, c.how, b.cond, c.guard_arm from call c left join branch b on b.id=c.guard "
                   "where callee=? and c.kind != 'defines' order by 1, 2", f):
            print(f"{r[0]}:{r[1]} ({r[2]})" + (f"  when [{r[3]}] is {r[4]}" if r[3] else ""))
    elif cmd == "eapi":
        # Portage 3.0.84 knows EAPI 10 only under its testing name.
        known = {r[0] for r in q("select distinct eapi from eapi_attr")}
        a = [x if x in known else x + "-pre" for x in a]
        for r in q("select f.path, b.line, f.qual, b.kind, b.cond, x.outcome, y.outcome, i.origin from branch_eapi x join branch_eapi y "
                   "on y.branch=x.branch and y.eapi=? join branch b on b.id=x.branch join func f on f.id=b.func "
                   "join branch_eapi_info i on i.branch=b.id where x.eapi=? and x.outcome is not y.outcome order by 1, 2", a[1], a[0]):
            print(f"{r[0]}:{r[1]} {r[2]}  {r[3]} [{r[4]}]  {a[0]}: {r[5]}  {a[1]}: {r[6]}  (EAPI of: {r[7]})")
    elif cmd == "flow":
        f = find(a[0])
        for r in q("select func, line, args from call where callee=? and args is not null order by 1, 2", f):
            print(f"{r[0]}:{r[1]}  {r[2]}")
    elif cmd == "bug":
        print(*q("select summary, status, resolution from bug where id=?", int(a[0]))[:1])
        for r in q("select distinct source, func, line, commit_sha from bugref where bug=? order by 2, 3", int(a[0])):
            print(" ", *[str(x)[:120] for x in r if x])
    elif cmd == "dot":
        f = find(a[0])
        esc = lambda s: str(s).replace("\\", "\\\\").replace('"', '\\"')  # noqa: E731
        cond = dict(q("select node, cond from branch where func=? and node is not null order by ord desc", f))
        print(f'digraph "{esc(f)}" {{ node [shape=box, fontname=monospace];')
        for n, k, l, e in q("select n, kind, line, end from node where func=?", f):
            text = f"{k} {l}" + (f"-{e}" if e != l else "") + (f"\\n{esc(cond[n][:80])}" if n in cond and k not in ("block", "entry") else "")
            print(f'  n{n} [label="{text}"{", shape=diamond" if k not in ("block", "entry", "exit", "raise") else ""}];')
        for s, d, l in q("select src, dst, label from edge where func=?", f):
            print(f'  n{s} -> n{d} [label="{esc("" if l == "next" else l[:60])}"];')
        print("}")
    elif cmd == "suspects":
        for r in q("select func, line, claim, evidence, verdict, verdict_note from suspect order by verdict, func"):
            print(f"{r[0]}:{r[1]} [{r[4] or 'not reviewed'}]\n  {r[2]}\n  {r[3]}\n  {r[5] or ''}")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
