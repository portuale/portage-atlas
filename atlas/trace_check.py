"""Compare the control-flow graph with real executions of Portage's own tests.

Every line-to-line step taken inside a traced function must be a path in the
graph. Usage: trace_check TESTDIR[#I/N][,...] FILE [FILE...]
"""
import ast
import collections
import glob
import importlib
import io
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest

from .build import DB, checkout

SILENT = {"try", "except", "finally", "entry"}


def main():
    db = sqlite3.connect(DB)
    root = checkout(db.execute("select value from meta where key='commit'").fetchone()[0])
    sys.path.insert(0, os.path.join(root, "lib"))
    sys.dont_write_bytecode = True
    if "PORTAGE_GNUPGHOME" not in os.environ:
        home = os.path.join(tempfile.mkdtemp(prefix="atlas-gpg-"), "gnupg")
        shutil.copytree(os.path.join(root, "lib/portage/tests/.gnupg"), home, ignore=shutil.ignore_patterns("S.gpg-agent*"))
        os.chmod(home, 0o700)
        os.environ["PORTAGE_GNUPGHOME"] = home
    targets = {os.path.join(root, f): f for f in sys.argv[2:]}
    withs, noise = {}, {}
    for full, short in targets.items():
        with open(full, encoding="utf-8") as f:
            tree = list(ast.walk(ast.parse(f.read())))
        withs[short] = {n.lineno for n in tree if isinstance(n, (ast.With, ast.AsyncWith))}
        # tests of later except clauses, and bare strings, are not steps of their own
        noise[short] = {h.lineno for n in tree if isinstance(n, ast.Try) for h in n.handlers[1:]} | {
            n.lineno for n in tree if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)}
    resumed = {}
    steps = collections.defaultdict(collections.Counter)

    def tracer(frame, event, arg):
        path = targets.get(frame.f_code.co_filename)
        if path is None:
            return None
        key = (path, frame.f_code.co_firstlineno, frame.f_code.co_name)
        last = [0]
        gen = frame.f_code.co_flags & 0x220  # generators report a return at every yield
        if gen:
            last = resumed.setdefault(id(frame), (last, frame))[0]
        heads = withs[path]

        entered = set()

        def local(frame, event, arg):
            if event == "line" and frame.f_lineno in noise[path]:
                return local
            if event == "line":
                if frame.f_lineno in heads and frame.f_lineno in entered:
                    return local  # leaving a with block reports its first line again
                entered.add(frame.f_lineno)
                steps[key][last[0], frame.f_lineno] += 1
                last[0] = frame.f_lineno
            elif event == "exception":
                last[0] = -abs(last[0])
            elif event == "return" and arg is not None and not gen:
                steps[key][last[0], "exit"] += 1
            return local
        return local

    sys.settrace(tracer)
    suite = unittest.TestSuite()
    for d in sys.argv[1].split(","):
        d, _, shard = d.partition("#")  # resolver#0/4 runs a quarter of the files
        i, n = map(int, shard.split("/")) if shard else (0, 1)
        for p in sorted(glob.glob(os.path.join(root, "lib/portage/tests", d, "test*.py")))[i::n]:
            m = importlib.import_module(f"portage.tests.{d.replace('/', '.')}.{os.path.basename(p)[:-3]}")
            suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(m))
    out = io.StringIO()
    res = unittest.TextTestRunner(stream=out).run(suite)
    sys.settrace(None)
    for _, e in (res.errors + res.failures)[:2]:
        print(e[-700:])
    print(f"tests run {res.testsRun}, failures {len(res.failures)}, errors {len(res.errors)}")

    good, bad, unknown, used, arms = 0, [], 0, set(), 0
    for (path, first, name), seen in steps.items():
        row = db.execute("select id from func where path=? and line=? and kind not in ('module','lambda')", (path, first)).fetchone()
        if row is None:
            unknown += 1
            continue
        fid = row[0]
        nodes = db.execute("select n, kind, line, end from node where func=? order by n", row).fetchall()
        edges = collections.defaultdict(list)
        for a, b, l in db.execute("select src, dst, label from edge where func=?", row):
            edges[a].append((b, l))
        kind = {n: k for n, k, *_ in nodes}
        at = collections.defaultdict(set)
        for n, k, a, b in nodes[3:]:
            for l in range(a, b + 1):
                at[l].add(n)
        for (a, b), c in seen.items():
            exc, a = a < 0, abs(a)
            src = at[a] if a else {0}
            dst = {1} if b == "exit" else at.get(b, set())
            if src & dst:
                good += 1
                continue
            if b == "exit" and any(kind[n] == "for" for n in src) or not dst and len(nodes) == 3:
                continue  # CPython visits the for line again to drop the iterator; or a docstring-only body
            if exc:  # an exception may leave any node: only the landing must exist
                good += 1
                continue
            todo, done, hit = [(s, s) for s in src], set(), False
            while todo:
                n, via = todo.pop()
                for m, l in edges[n]:
                    if m in dst:
                        used.add((fid, n, l))
                        hit = True
                    elif m not in done and kind[m] in SILENT:
                        done.add(m)
                        todo.append((m, via))
            if hit:
                good += 1
            else:
                bad.append((fid, a, b, c))
    print(f"functions traced {len(steps)} ({unknown} lambdas/comprehensions skipped); distinct steps in the graph {good}, not in the graph {len(bad)}")
    for x in bad[:25]:
        print("  ", *x)
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
