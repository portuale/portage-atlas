"""Independent checks of the skeleton. Exits 1 if one fails."""
import ast
import collections
import json
import os
import re
import sqlite3
import sys

from .build import DB, checkout


def main():
    db = sqlite3.connect(DB)
    q = lambda s, *a: db.execute(s, a).fetchall()  # noqa: E731
    root = checkout(q("select value from meta where key='commit'")[0][0])
    bad = 0

    def report(name, problems, total):
        nonlocal bad
        bad += bool(problems)
        print(f"{'FAIL' if problems else 'ok  '} {name}: {total - len(problems)}/{total}", *problems[:6], sep="\n       " if problems else " ")

    fs = q("select path, status from file where lang is not null")
    report("files parsed", [f for f in fs if f[1] != "ok" and not f[0].startswith("src/")], len(fs))
    print("info C files where macros defeat the grammar:", *[f"{p} ({s})" for p, s in fs if s != "ok"], sep="\n       ")
    # Python: count the constructs again with a plain walk of the syntax tree.
    want, got, fw, fg = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    kinds = {ast.If: "if", ast.While: "while", ast.For: "for", ast.AsyncFor: "for", ast.IfExp: "ternary", ast.Match: "match",
             ast.Assert: "assert", ast.BoolOp: "bool"}
    for (p,) in q("select path from file where lang='python' and status='ok'"):
        with open(os.path.join(root, p), encoding="utf-8") as f:
            t = ast.parse(f.read())
        for n in ast.walk(t):
            if type(n) in kinds:
                want[p, kinds[type(n)]] += 1
            elif isinstance(n, ast.Try):
                want[p, "try"] += bool(n.handlers)
                want[p, "try-finally"] += not n.handlers
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                fw[p] += 1
            elif isinstance(n, ast.comprehension):
                want[p, "comp-if"] += len(n.ifs)
    for p, k, n in q("select path, b.kind, count(*) from branch b join func f on f.id=func where lang='python' group by 1, 2"):
        if k != "suppress":
            got[p, "bool" if k.startswith("bool") else k] += n
    for p, n in q("select path, count(*) from func where lang='python' and kind != 'module' group by 1"):
        fg[p] = n
    keys = sorted(set(want) | set(got))
    report("Python forks per file and kind", [(k, want[k], got[k]) for k in keys if want[k] != got[k]], len(keys))
    report("Python functions per file", [(k, fw[k], fg[k]) for k in fw if fw[k] != fg[k]], len(fw))
    # Shell: every `name() ` at the start of a line must be a function.
    miss, tot = [], 0
    for (p,) in q("select path from file where lang='shell'"):
        have = {r[0] for r in q("select line from func where path=? and kind='function'", p)}
        with open(os.path.join(root, p), encoding="utf-8") as f:
            for i, l in enumerate(f, 1):
                if re.match(r"\s*(function\s+)?[\w-]+\s*\(\)", l):
                    tot += 1
                    if i not in have:
                        miss.append((p, i, l.strip()))
    report("shell functions found by a plain regex", miss, tot)
    # Graph shape: each fork with a node must have an edge per arm.
    probs, tot = [], 0
    out = collections.defaultdict(set)
    for f, s, l in q("select func, src, label from edge"):
        out[f, s].update(l.split("; "))
    for i, f, n, arms, k in q("select id, func, node, arms, kind from branch where node is not null and kind in "
                              "('if','elif','and','or','while','until','for','case','match','switch','assert')"):
        tot += 1
        miss = [a for a in json.loads(arms) if a not in out[f, n]]
        if miss:
            probs.append((i, k, miss, sorted(out[f, n])))
    report("forks with an edge for every arm", probs, tot)
    dead = q("select id, unreachable from func where unreachable != '[]'")
    print(f"info unreachable code in {len(dead)} functions:", *[d[0] for d in dead])
    c = dict(q("select how, count(*) from call where kind in ('call') group by 1"))
    print("info call resolution:", c)
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
