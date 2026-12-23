"""Portage (atlas.db) against Portuale (portuale.db).

    python -m atlas.compare map NAME           the counterparts of a Portage function, and their note
    python -m atlas.compare coverage [PREFIX]  per Portage file: functions with a counterpart / all
    python -m atlas.compare missing PREFIX     Portage functions nothing in Portuale points at, most forks first

The pairs come from Portuale's own `// Portage:` comments and notes, and from the scripts it copies.
    python -m atlas.compare scripts             copied shell functions that Portuale changed or dropped
 "No counterpart" means that nothing
points at the function: it may be missing, renamed without a comment, or left out on purpose.
"""
import collections
import os
import sqlite3
import sys

from .build import DB, ROOT


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("map", "coverage", "missing", "scripts"):
        print(__doc__)
        return 2
    db = sqlite3.connect(DB)
    db.execute("attach ? as r", (os.path.join(ROOT, "portuale.db"),))
    q = lambda s, *x: db.execute(s, x).fetchall()  # noqa: E731
    if a[0] == "map":
        ids = q("select id from func where id=? or qual=?", a[1], a[1]) or q("select id from func where id like ?", f"%{a[1]}%")
        for (i,) in ids[:10]:
            print(i)
            rows = q("select p.func, p.source, f.line, f.n_branch from r.portage_ref p join r.func f on f.id=p.func "
                     "where p.portage_id=? order by p.source, p.func", i)
            for func, source, line, n in rows:
                print(f"  {func}:{line}  ({n} forks, {source})")
                for h, t in q("select heading, substr(text, 1, 300) from r.note where func=?", func):
                    print(f"    note {h}: {' '.join(t.split())}")
            if not rows:
                print("  nothing points at it")
        return 0
    if a[0] == "scripts":
        state = dict(q("select portage_id, source from r.portage_ref where source in ('copy', 'changed copy')"))
        files = {x for (x,) in q("select path from r.file where lang='shell'")}
        rows = q("select id, path, line, qual from func where lang='shell' and kind='function' order by path, line")
        for i, path, line, qual in rows:
            if state.get(i) == "changed copy":
                print(f"changed  {path}:{line} {qual}")
            elif i not in state:
                print(f"{'dropped' if path in files else 'no file'}  {path}:{line} {qual}")
        n = collections.Counter(state.get(i, "absent") for i, *_ in rows)
        print(dict(n))
        return 0
    prefix = a[1] if len(a) > 1 else ""
    have = {x for (x,) in q("select distinct portage_id from r.portage_ref")}
    rows = q("select id, path, qual, line, n_branch from func where path like ? and kind in ('def', 'async', 'function') "
             "and lang in ('python', 'shell') and qual not like '%<%'", prefix + "%")
    if a[0] == "missing":
        for i, path, qual, line, n in sorted(rows, key=lambda r: -r[4]):
            if i not in have:
                print(f"{n:4} forks  {path}:{line} {qual}")
        return 0
    by = collections.defaultdict(lambda: [0, 0, 0, 0])
    for i, path, _, _, n in rows:
        c = by[path]
        c[0] += i in have
        c[1] += 1
        c[2] += n if i in have else 0
        c[3] += n
    total = [sum(x) for x in zip(*by.values())] if by else [0] * 4
    for path, c in sorted(by.items(), key=lambda x: -x[1][3])[:40]:
        print(f"{c[0]:4}/{c[1]:<4} functions  {c[2]:5}/{c[3]:<5} forks  {path}")
    print(f"{total[0]:4}/{total[1]:<4} functions  {total[2]:5}/{total[3]:<5} forks  TOTAL ({len(by)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
