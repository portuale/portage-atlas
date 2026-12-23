"""Static, browsable pages from atlas.db.

    python -m atlas.export_web OUTDIR [PATH_PREFIX...]

Writes the viewer (web/) and its data to OUTDIR. With prefixes, only those files are exported.
Suspected defects are never exported. Graphs are drawn by Graphviz (`dot`).
"""
import collections
import concurrent.futures
import json
import os
import shutil
import sqlite3
import subprocess
import sys

from .build import DB, ROOT


def esc(s):
    return str(s).replace("\\", "\\\\").replace('"', '\\"')


def short(s, n):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[:n - 1] + "…"


def review(note):
    """The reviewer's verdict on a reason, as the label the page shows."""
    word = (note or "").split(" ")[0]
    return {"good": "reviewed", "restates": "restates", "weak_source": "weak source", "not": "not verified"}.get(word, "not reviewed")


def dot_source(f):
    out = ['digraph g { bgcolor="transparent"; ranksep=0.35; nodesep=0.25;',
           'node [shape=box, style="rounded", fontname="monospace", fontsize=10];',
           'edge [fontname="monospace", fontsize=9, arrowsize=0.7];']
    for n, kind, a, b in f["nodes"]:
        where = f"L{a}" if a == b else f"L{a}-{b}"
        ords = f["at"].get(n, [])
        classes, shape = [kind if kind in ("entry", "exit", "raise", "block") else "fork"], ""
        if kind == "entry":
            lines = ["start", where]
        elif kind == "exit":
            lines = ["end"]
        elif kind == "raise":
            lines = ["raises"]
        elif ords:
            lines = [f"#{ords[0]} {kind} {where}", short(f["cond"][ords[0]], 46)]
            shape = ", shape=diamond" if len(lines[1]) < 22 else ""
            if f["eapi"] & set(ords):
                classes.append("eapi")
        else:
            lines = [f"{kind if kind != 'block' else ''} {where}".strip()]
            lines += [short(t, 46) for t in f["leaves"].get(n, [])[:2]]
            calls = f["calls"].get(n, [])
            if calls:
                lines.append(short("calls " + ", ".join(calls), 46))
        label = "\\n".join(esc(x) for x in lines)
        out.append(f'n{n} [id="n{n}", class="{" ".join(classes)}", label="{label}"{shape}];')
    for s, d, label in f["edges"]:
        out.append(f'n{s} -> n{d} [label="{esc("" if label == "next" else short(label, 28))}"];')
    out.append("}")
    return "\n".join(out)


def draw(source):
    try:
        svg = subprocess.run(["dot", "-Tsvg"], input=source, capture_output=True, text=True, timeout=60, check=True).stdout
    except (subprocess.SubprocessError, OSError):
        return None
    return svg[svg.index("<svg"):]


def main():
    out, prefixes = sys.argv[1], sys.argv[2:] or [""]
    db = sqlite3.connect(DB)
    q = lambda s, *a: db.execute(s, a).fetchall()  # noqa: E731
    meta = dict(q("select key, value from meta"))
    paths = sorted({p for x in prefixes for (p,) in q("select path from file where path like ?", x + "%")})
    shutil.copytree(os.path.join(ROOT, "web"), out, dirs_exist_ok=True)
    data = os.path.join(out, "data")
    os.makedirs(data, exist_ok=True)
    index = []
    for path in paths:
        funcs = q("select id, qual, kind, line, end, params from func where path=? order by line", path)
        if not funcs:
            continue
        name = path.replace("/", "%") + ".json"
        pages, sources = {}, {}
        for fid, qual, kind, line, end, params in funcs:
            branches = q("select id, ord, kind, line, cond, guards, node from branch where func=? order by ord", fid)
            f = {"nodes": q("select n, kind, line, end from node where func=? order by n", fid),
                 "edges": q("select src, dst, label from edge where func=? order by src, dst", fid),
                 "cond": {o: c for _, o, _, _, c, _, _ in branches}, "at": collections.defaultdict(list),
                 "leaves": collections.defaultdict(list), "calls": collections.defaultdict(list), "eapi": set()}
            forks = []
            for bid, o, bkind, bline, cond, guards, node in branches:
                if node is not None:
                    f["at"][node].append(o)
                eapi = dict(q("select eapi, outcome from branch_eapi where branch=?", bid))
                if eapi:
                    f["eapi"].add(o)
                why, srcs = None, []
                for reason, source, ref, quote, note in q("select reason, source, ref, quote, note from reason where branch=?", bid):
                    if reason:
                        why = {"text": reason, "review": review(note)}
                        srcs.append([source, ref, quote])
                if why:
                    why["src"] = srcs
                forks.append({"o": o, "kind": bkind, "line": bline, "cond": cond, "depth": len(json.loads(guards)),
                              "node": node, "eapi": eapi or None, "why": why,
                              "comments": [t for (t,) in q("select text from comment where branch=? order by line", bid)]})
            for node, ekind, text in q("select node, kind, text from exit where func=?", fid):
                f["leaves"][node].append(f"{ekind} {text or ''}".strip() if not str(text).startswith(ekind) else text)
            calls = []
            for cline, target, callee, node, guard, how in q(
                    "select line, target, callee, node, guard, how from call where func=? and kind != 'defines' order by line", fid):
                if callee:
                    f["calls"][node].append(callee.split("::")[-1])
                    calls.append([cline, callee, how, None if guard is None else guard.rsplit("#", 1)[1]])
            callers = q("select distinct c.func, c.line, b.cond, c.guard_arm from call c left join branch b on b.id=c.guard "
                        "where c.callee=? and c.kind != 'defines' order by 1, 2", fid)
            purpose = q("select purpose from card where func=? and status='ok'", fid)
            pages[fid] = {"qual": qual, "kind": kind, "line": line, "end": end, "params": params,
                          "purpose": purpose[0][0] if purpose else None, "forks": forks, "calls": calls, "callers": callers}
            sources[fid] = dot_source(f)
            index.append([fid, qual, line, len(forks), len(f["eapi"]), name])
        with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
            for fid, svg in zip(sources, pool.map(draw, sources.values())):
                pages[fid]["svg"] = svg
        with open(os.path.join(data, name), "w") as h:
            json.dump(pages, h, ensure_ascii=False, separators=(",", ":"))
        print(f"{path}: {len(pages)} functions, {sum(p['svg'] is None for p in pages.values())} without graph")
    with open(os.path.join(data, "index.json"), "w") as h:
        json.dump({"commit": meta["commit"], "version": meta.get("describe") or meta.get("version"), "funcs": index},
                  h, separators=(",", ":"))


if __name__ == "__main__":
    main()
