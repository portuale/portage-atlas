"""Build portuale.db, the atlas of Portuale, with the same tables as atlas.db plus two:

  note(func, path, heading, text)            the hand-written section of LLM/code-notes for a function
  portage_ref(func, file, name, portage_id, source)
      a Portage function a Portuale function points at. source "comment": a `// Portage:` comment;
      "note": a function name quoted in its note (weaker). "copy" / "changed copy": the same function in Portuale's
      copy of a Portage script, identical or not.

    .venv/bin/python -m atlas.portuale [REPOSITORY] [REVISION]

No model involved. Calls are matched by name, so they are less exact than for Portage.
"""
import collections
import json
import os
import re
import sqlite3
import subprocess
import sys
import tarfile
import time

from . import eapi, ex_rs, ex_sh
from .build import DB, INDEX, ROOT, SCHEMA, attach, bugs
from .cfg import sha

OUT = os.path.join(ROOT, "portuale.db")
EXTRA = """
create table note(func text, path text, heading text, text text);
create table portage_ref(func text, file text, name text, portage_id text, source text);
create index i10 on note(func); create index i11 on portage_ref(func); create index i12 on portage_ref(portage_id);
"""
COMMON = {"new", "len", "iter", "get", "push", "insert", "contains", "clone", "map", "filter", "collect", "to_string",
          "unwrap", "from", "into", "next", "default", "is_empty", "as_str", "join", "split", "find", "any", "all",
          "extend", "remove", "fmt", "eq", "cmp", "drop", "write", "read", "run", "parse", "open", "take", "count"}
J = lambda x: json.dumps(x, ensure_ascii=False)  # noqa: E731


def checkout(repo, rev):
    root = os.path.join(ROOT, ".cache", "portuale-" + rev[:12])
    if not os.path.isdir(root):
        p = subprocess.Popen(["git", "-C", repo, "archive", rev, "crates", "bin", "LLM/code-notes"], stdout=subprocess.PIPE)
        with tarfile.open(fileobj=p.stdout, mode="r|") as t:
            t.extractall(root, filter="data")
        assert p.wait() == 0
    return root


def test_modules(root):
    """Paths declared as `#[cfg(test)] mod name;`: test code that does not live in a tests/ directory."""
    out = []
    for d, _, files in os.walk(os.path.join(root, "crates")):
        for f in files:
            if not f.endswith(".rs"):
                continue
            with open(os.path.join(d, f), encoding="utf-8") as h:
                src = h.read()
            base = d if f in ("mod.rs", "lib.rs", "main.rs") else os.path.join(d, f[:-3])
            for m in re.finditer(r'#\[cfg\(test\)\]\s*(?:#\[path = "([^"]+)"\]\s*)?(?:pub(?:\([a-z]+\))? )?mod (\w+);', src):
                target = os.path.join(d, m[1]) if m[1] else os.path.join(base, m[2])
                out.append(os.path.relpath(target.removesuffix(".rs").removesuffix("/mod"), root))
    return out


def sources(root):
    tests = test_modules(root)
    for top, lang, end in (("crates", "rust", ".rs"), ("bin", "shell", ".sh")):
        for d, dirs, files in os.walk(os.path.join(root, top)):
            dirs[:] = sorted(x for x in dirs if x not in ("tests", "benches", "fixtures"))
            for f in sorted(files):
                path = os.path.relpath(os.path.join(d, f), root)
                if lang == "shell":
                    with open(os.path.join(d, f), "rb") as h:
                        head = h.readline(200)
                    code = f.endswith(end) or re.match(rb"#!.*\b(ba)?sh\b", head) or "-qa-check.d/" in path
                else:
                    code = f.endswith(end)
                if code and f != "tests.rs" and not os.path.islink(os.path.join(d, f)) and \
                        not any(path == t + ".rs" or path.startswith(t + "/") for t in tests):
                    yield path, lang


class Names:
    def __init__(self, files):
        self.local = {(f["path"], x["func"]["qual"]) for f in files for x in f["funcs"]}
        self.by_name = collections.defaultdict(list)
        for p, q in sorted(self.local):
            self.by_name[q.split(".")[-1]].append((p, q))

    def rust(self, f, d, text):
        """(targets, how)"""
        parts = [x for x in re.split(r"::|\.", re.sub(r"::<.*", "", text)) if x]
        name, first = parts[-1], parts[0]
        impl = d.get("cls")
        if first in ("self", "Self") and impl and len(parts) == 2:
            k = (f["path"], f"{impl}.{name}")
            if k in self.local:
                return [k], "self"
        c = self.by_name.get(name, [])
        if len(parts) > 1 and first != "?":
            owner = parts[-2]
            owner = f["uses"].get(owner, owner).split("::")[-1]
            hit = [(p, q) for p, q in c if q.split(".")[-2:-1] == [owner] or
                   "." not in q and os.path.splitext(os.path.basename(p))[0] == owner]
            if len(hit) == 1:
                return hit, "import"
        if first != "?":
            same = [x for x in c if x[0] == f["path"] and x[1] == name]
            if same:
                return same, "local"
        if c and name not in COMMON:
            return c[:12], "unique-name" if len(c) == 1 else "by-name"
        return [], "unresolved" if first == "?" else "external"


def notes(root, path):
    """[(heading, symbol, text)] of the notes file that belongs to a source file."""
    m = re.match(r"crates/([^/]+)/(?:src/)?(.*)\.rs$", path)
    f = m and os.path.join(root, "LLM", "code-notes", m[1], m[2] + ".md")
    if not f or not os.path.exists(f):
        return
    with open(f, encoding="utf-8") as h:
        for part in re.split(r"(?m)^## ", h.read())[1:]:
            head, _, body = part.partition("\n")
            sym = head.split()[-1].strip("`").replace("::", ".") if head.split() else ""
            yield head.strip(), sym, body.strip()


class Portage:
    """Function names of atlas.db, to resolve references."""

    def __init__(self):
        db = sqlite3.connect(DB)
        self.by_name = collections.defaultdict(list)
        for i, p, q in db.execute("select id, path, qual from func where kind != 'module'"):
            self.by_name[q.split(".")[-1]].append((i, p, q))
        self.shell = dict(db.execute("select id, sha from func where lang='shell'"))

    def comment(self, text):
        """(file, name, id) for each `Portage: <file>, <function>` in a comment."""
        text = re.sub(r"(?m)^\s*//[/!]?", " ", text)
        for m in re.finditer(r"Portage:\s*`?([\w./-]+)`?\s*[,:]\s*([^()\n;]+)", text):
            file = m[1].rstrip(".")
            for tok in re.findall(r"[A-Za-z_][\w.]*", m[2]):
                name = tok.rstrip(".").split(".")[-1]
                hit = [i for i, p, q in self.by_name.get(name, []) if p == file or p.endswith("/" + file)]
                if len(hit) == 1:
                    yield file, name, hit[0]

    def quoted(self, text):
        for name in set(re.findall(r"`(_?[a-z]+(?:_[a-z0-9]+)+)(?:\(\))?`", text)):
            hit = self.by_name.get(name, [])
            if len(hit) == 1 and len(name) >= 8:
                yield hit[0][1], name, hit[0][0]


def main():
    t0 = time.time()
    repo = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "portuale")
    git = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True, text=True).stdout.strip()  # noqa: E731
    rev = git("rev-parse", (sys.argv[2] if len(sys.argv) > 2 else "HEAD") + "^{commit}")
    root = checkout(repo, rev)
    ex_sh.PRED.update(eapi.shell_table(root))
    parsed = []
    for path, lang in sources(root):
        with open(os.path.join(root, path), "rb") as h:
            raw = h.read()
        r = (ex_rs if lang == "rust" else ex_sh).extract(path, raw)
        parsed.append(dict(r, text=raw.decode(errors="replace"), sha=sha(raw)))
    names, portage = Names(parsed), Portage()
    shell_names = collections.defaultdict(list)
    for f in parsed:
        if f["lang"] == "shell":
            for x in f["funcs"]:
                shell_names[x["func"]["qual"].split("~")[0]].append((f["path"], x["func"]["qual"]))
    rows = collections.defaultdict(list)
    for f in parsed:
        p = f["path"]
        rows["file"].append((p, f["lang"], f["text"].count("\n"), f["sha"],
                             "parse errors at lines " + J(sorted(set(f["errors"]))) if f.get("errors") else "ok"))
        seen = collections.Counter()
        for x in f["funcs"]:  # cfg-gated twins share a name
            d = x["func"]
            seen[d["qual"]] += 1
            fid = f"{p}::{d['qual']}" + (f"~{seen[d['qual']]}" if seen[d["qual"]] > 1 else "")
            d["id"] = fid
            rows["func"].append((fid, p, d["qual"], d["kind"], d["lang"], d["line"], d["end"], d.get("cls"),
                                 J(d.get("params")), d.get("doc"), J(d.get("decorators")), d["sha"],
                                 J(d.get("def_guards") or []), J(d["unreachable"]), len(x["branches"])))
            rows["node"] += [(fid, i, n["kind"], n["line"], n.get("end", n["line"])) for i, n in enumerate(x["nodes"])]
            rows["edge"] += [(fid, *e) for e in x["edges"]]
            B = lambda g: (f"{fid}#{g[0]}", g[1]) if g and g[0] is not None else (None, None)  # noqa: E731,B023
            for b in x["branches"]:
                bid = f"{fid}#{b['ord']}"
                rows["branch"].append((bid, fid, b["ord"], b["kind"], b["line"], b["end"], b["cond"], b["full"], b["node"],
                                       J(b["arms"]), J(b["guards"]), *B(b["guards"][-1] if b["guards"] else None),
                                       sha(b["kind"] + b["cond"])))
                e = b["eapi"]
                if e:
                    rows["branch_eapi"] += [(bid, k, {True: "true", False: "false", None: "depends"}.get(v, v)
                                             if not isinstance(v, str) else v) for k, v in e["map"].items()]
            for c in x["calls"]:
                if c["kind"] == "defines":
                    tg, how = [(p, c["target"])], "defines"
                elif d["lang"] == "rust":
                    tg, how = names.rust(f, d, c["target"])
                else:
                    tg = shell_names.get(c["target"], [])
                    how = "sourced" if tg else "external"
                for t in tg or [None]:
                    rows["call"].append((fid, c["line"], c["target"][:200], c["kind"], c.get("args"), c["node"], *B(c["guard"]),
                                         f"{t[0]}::{t[1]}" if t else None, how))
            rows["exit"] += [(fid, e["line"], e["kind"], e["text"], e["node"], *B(e["guard"])) for e in x["exits"]]
        ids = {x["func"]["qual"]: x["func"]["id"] for x in reversed(f["funcs"])}
        refs = set()
        for q, o, rel, a, b, text in attach(f) if f["funcs"] else ():
            fid = ids[q]
            bid = f"{fid}#{o}" if o is not None else None
            rows["comment"].append((None, p, fid, bid, rel, a, b, text))
            rows["bugref"] += [(n, "comment", p, fid, bid, a, None) for n in bugs(text)]
            refs |= {(fid, *r, "comment") for r in portage.comment(text)}
        for heading, sym, body in notes(root, p):
            hit = [i for q, i in ids.items() if q == sym] or [i for q, i in ids.items() if q.endswith("." + sym)]
            fid = hit[0] if len(hit) == 1 else ids.get("<module>") if heading == "module" else None
            rows["note"].append((fid, p, heading, body))
            if fid:
                refs |= {(fid, *r, "comment") for r in portage.comment(body)}
                refs |= {(fid, *r, "note") for r in portage.quoted(body)}
        if f["lang"] == "shell":
            for x in f["funcs"]:
                d = x["func"]
                old = portage.shell.get(f"{p}::{d['qual']}")
                if old:
                    refs.add((d["id"], p, d["qual"], f"{p}::{d['qual']}", "copy" if old == d["sha"] else "changed copy"))
        strong = {(r[0], r[3]) for r in refs if r[4] == "comment"}
        rows["portage_ref"] += sorted(r for r in refs if r[4] != "note" or (r[0], r[3]) not in strong)

    tmp = OUT + ".new"
    if os.path.exists(tmp):
        os.unlink(tmp)
    db = sqlite3.connect(tmp)
    db.executescript(SCHEMA + EXTRA)
    for t, rs in rows.items():
        db.executemany(f"insert into {t} values({','.join('?' * len(rs[0]))})", rs)
    db.executemany("insert into meta values(?,?)", [("commit", rev), ("describe", git("describe", "--always", rev))])
    db.executescript(INDEX)
    db.commit()
    db.close()
    os.replace(tmp, OUT)
    print(f"{OUT} written in {time.time() - t0:.1f}s; " + ", ".join(f"{k} {len(v)}" for k, v in rows.items()))


if __name__ == "__main__":
    main()
