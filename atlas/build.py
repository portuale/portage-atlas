"""Build atlas.db: the machine-made half of the atlas. No model involved.

    .venv/bin/python -m atlas.build [COMMIT]
"""
import collections
import concurrent.futures as cf
import json
import os
import re
import sqlite3
import subprocess
import sys
import tarfile
import time

from . import eapi, ex_c, ex_py, ex_sh
from .cfg import sha

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GIT = os.path.join(ROOT, ".cache", "portage.git")
DB = os.path.join(ROOT, "atlas.db")
COMMIT = "327efffc9900cf441985ad5d432a7639685b44e9"
BUG = re.compile(r"(?:bugs?\s*(?:report\s*)?[:#]?\s*#?|bugs\.gentoo\.org/(?:show_bug\.cgi\?id=)?)(\d{4,7})((?:\s*(?:,|and|&)\s*#?\d{5,7})*)", re.I)
COMMON = set(dir(dict) + dir(list) + dir(set) + dir(str) + dir(bytes) + dir(object)) | {
    "write", "read", "close", "flush", "open", "send", "group", "match", "search", "put", "result", "done",
    "cancel", "wait", "poll", "start", "run", "next", "append", "fileno", "seek", "tell", "exception"}


def bugs(text):
    out = []
    for m in BUG.finditer(text):
        out += [int(m[1])] + [int(x) for x in re.findall(r"\d+", m[2])]
    return sorted(set(out))


def git(*a, **k):
    return subprocess.run(["git", "-C", GIT, *a], capture_output=True, check=True, **k).stdout


def checkout(commit):
    root = os.path.join(ROOT, ".cache", "src-" + commit[:12])
    if not os.path.isdir(root):
        p = subprocess.Popen(["git", "-C", GIT, "archive", commit], stdout=subprocess.PIPE)
        with tarfile.open(fileobj=p.stdout, mode="r|") as t:
            t.extractall(root, filter="data")
        assert p.wait() == 0
    return root


def sources(root, commit):
    """[(path, language)] for production code, plus what was left out and why."""
    out, skipped = [], []
    for row in git("ls-tree", "-r", commit, text=True).splitlines():
        meta, path = row.split("\t", 1)
        mode = meta.split()[0]
        if not path.startswith(("lib/", "bin/", "misc/", "src/", "cnf/")):
            continue
        if mode == "120000":
            skipped.append((path, "symlink to " + os.readlink(os.path.join(root, path))))
            continue
        if "/tests/" in path:
            skipped.append((path, "test"))
            continue
        with open(os.path.join(root, path), "rb") as f:
            head = f.readline(200)
        if path.endswith(".py") or b"python" in head and head.startswith(b"#!"):
            out.append((path, "python"))
        elif path.endswith((".c", ".h")):
            out.append((path, "c"))
        elif path.endswith(".sh") or re.match(rb"#!.*\b(ba)?sh\b", head) or "-qa-check.d/" in path and "meson" not in path:
            out.append((path, "shell"))
        else:
            skipped.append((path, "not code"))
    return out, skipped


def init(attrs, preds, shell):
    ex_py.Ctx.attrs, ex_py.Ctx.preds = attrs, preds
    ex_sh.PRED.update(shell)


def parse(job):
    root, path, lang = job
    with open(os.path.join(root, path), "rb") as f:
        raw = f.read()
    try:
        r = {"python": lambda: ex_py.extract(path, raw.decode()), "shell": lambda: ex_sh.extract(path, raw),
             "c": lambda: ex_c.extract(path, raw)}[lang]()
    except Exception as e:  # noqa: BLE001  recorded as a coverage gap
        return dict(path=path, lang=lang, failed=repr(e), funcs=[], comments=[], text=raw.decode(errors="replace"))
    r["text"] = raw.decode(errors="replace")
    r["sha"] = sha(raw)
    return r


def blame(job):
    commit, path = job
    cache = os.path.join(ROOT, ".cache", "blame-moves-" + commit[:12], path.replace("/", "%"))
    if os.path.exists(cache):
        with open(cache) as f:
            return path, f.read().split()
    # Look through reformatting commits (Portage lists them) and code moved between files.
    out = git("blame", "-w", "-s", "-l", "--root", "-M", "-C", "-C", "--ignore-revs-file",
              os.path.join(ROOT, ".cache", "src-" + commit[:12], ".git-blame-ignore-revs"), commit, "--", path)
    rows = [l.split(b" ", 1)[0].decode().lstrip("^?*") for l in out.splitlines()]
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    with open(cache, "w") as f:
        f.write("\n".join(rows))
    return path, rows


# --- name resolution ------------------------------------------------------
class Names:
    def __init__(self, files):
        self.mod = {f["module"]: f for f in files if f["lang"] == "python" and "module" in f}
        self.funcs, self.methods, self.shell = {}, collections.defaultdict(list), collections.defaultdict(list)
        self.sub = collections.defaultdict(list)
        self.helpers = {}
        for f in files:
            for x in f["funcs"]:
                d = x["func"]
                self.funcs[(f["path"], d["qual"])] = d
                if f["lang"] == "shell":
                    self.shell[d["qual"].split("~")[0]].append((f["path"], d["qual"]))
            for c, k in f.get("classes", {}).items():
                for m, q in k["methods"].items():
                    self.methods[m].append((f["path"], q))
        for f in files:
            if f["path"].startswith("bin/"):
                self.helpers.setdefault(os.path.basename(f["path"]), (f["path"], "<module>"))
        self.cfun = {x["func"]["qual"]: (f["path"], x["func"]["qual"]) for f in files if f["lang"] == "c" for x in f["funcs"]}

    def lookup(self, dotted, depth=0):
        """('func'|'class'|'module', file, qual) for an absolute dotted name."""
        if depth > 8:
            return None
        parts = dotted.split(".")
        for i in range(len(parts), 0, -1):
            m = self.mod.get(".".join(parts[:i]))
            if m:
                rest = parts[i:]
                return ("module", m, None) if not rest else self.member(m, rest, depth + 1)
        return None

    def member(self, m, rest, depth=0):
        name = ".".join(rest)
        if (m["path"], name) in self.funcs:
            return "func", m, name
        for i in range(len(rest), 0, -1):
            c = ".".join(rest[:i])
            if c in m["classes"]:
                return ("class", m, c) if i == len(rest) else \
                    (self.method(m, c, rest[i], depth + 1) if i + 1 == len(rest) else None)
        for table in (m["imports"], m["assigns"]):
            if rest[0] in table and depth < 8:
                t = table[rest[0]]
                full = ".".join([t] + rest[1:])
                if table is m["assigns"]:
                    return self.member(m, full.split("."), depth + 1) if t.split(".")[0] != rest[0] else None
                r = self.lookup(full, depth + 1)
                if r:
                    return r
        sub = self.mod.get(m["module"] + "." + rest[0])
        if sub:
            return ("module", sub, None) if len(rest) == 1 else self.member(sub, rest[1:], depth + 1)
        return None

    def bases(self, m, c):
        for b in m["classes"][c]["bases"]:
            r = self.member(m, b.split("."))
            if r and r[0] == "class":
                yield r[1], r[2]

    def method(self, m, c, name, depth=0, skip=False):
        if depth > 12:
            return None
        k = m["classes"][c]
        if name in k["methods"] and not skip:
            return "func", m, k["methods"][name]
        for bm, bc in self.bases(m, c):
            r = self.method(bm, bc, name, depth + 1)
            if r:
                return r
        return None

    def attr_type(self, m, c, name, depth=0):
        if depth > 12:
            return None
        t = m["classes"][c]["attr_types"].get(name)
        if t:
            r = self.member(m, t.split("."))
            return r if r and r[0] == "class" else None
        for bm, bc in self.bases(m, c):
            r = self.attr_type(bm, bc, name, depth + 1)
            if r:
                return r
        return None

    def target(self, r):
        """Turn a lookup result into the function that runs when it is called."""
        if r is None or r[0] == "module":
            return None
        if r[0] == "class":
            i = self.method(r[1], r[2], "__init__") or self.method(r[1], r[2], "__new__")
            return (i[1]["path"], i[2]) if i else (r[1]["path"], "class " + r[2])
        return r[1]["path"], r[2]

    def python(self, f, d, text):
        """(targets, how)"""
        p = text.split(".")
        cls = d.get("cls")
        if p[0] in ("self", "cls") and cls in f["classes"]:
            if len(p) == 2:
                r = self.target(self.method(f, cls, p[1]))
                if r:
                    return [r], "self"
            if len(p) == 3:
                t = self.attr_type(f, cls, p[1])
                r = t and self.target(self.method(t[1], t[2], p[2]))
                if r:
                    return [r], "attr-type"
        elif text.startswith("super().") and cls in f["classes"]:
            r = self.target(self.method(f, cls, text[8:], skip=True))
            return ([r], "super") if r else ([], "external")
        else:
            q = d["qual"].split(".")
            for i in range(len(q), 0, -1):
                k = (f["path"], ".".join(q[:i] + p))
                if k in self.funcs:
                    return [k], "local"
            t = d.get("types", {}).get(p[0])
            if t and len(p) == 2:
                r = self.member(f, t.split(".")) if re.fullmatch(r"[\w.]+", t) else None
                r = r and r[0] == "class" and self.target(self.method(r[1], r[2], p[1]))
                if r:
                    return [r], "var-type"
            imp = d.get("imports", {})
            if p[0] in imp:
                r = self.target(self.lookup(".".join([imp[p[0]]] + p[1:])))
                if r:
                    return [r], "import"
            r = self.target(self.member(f, p))
            if r:
                return [r], "import" if p[0] in f["imports"] else "module"
            if p[0] in imp or p[0] in f["imports"] or len(p) == 1:
                return [], "external"
        if len(p) > 1 and re.fullmatch(r"\w+", p[-1]) and p[-1] not in COMMON:
            c = self.methods.get(p[-1], [])
            if c:
                return c[:12], "unique-name" if len(c) == 1 else "by-name"
        return [], "unresolved" if len(p) > 1 else "external"

    def sh(self, f, d, text):
        c = self.shell.get(text, [])
        same = [x for x in c if x[0] == f["path"]]
        if same:
            return same, "local"
        if c:
            lib = [x for x in c if re.match(r"bin/[^/]+\.sh$", x[0])]
            return lib or c, "sourced" if lib else "by-name"
        if text in self.helpers:
            return [self.helpers[text]], "helper"
        return [], "external"


# --- evidence -------------------------------------------------------------
def comment_blocks(f):
    lines = f["text"].split("\n")
    com = dict(f["comments"])
    own = {n for n in com if not lines[n - 1].strip().startswith(("#", "//", "/*", "*"))}
    blocks, cur = [], []
    for n in sorted(com):
        if n in own:
            blocks.append((n, n, com[n], True))
        elif cur and n == cur[-1] + 1:
            cur.append(n)
        else:
            if cur:
                blocks.append((cur[0], cur[-1], "\n".join(com[x] for x in cur), False))
            cur = [n]
    if cur:
        blocks.append((cur[0], cur[-1], "\n".join(com[x] for x in cur), False))
    for a, b, text, trailing in blocks:
        b += text.count("\n") if f["lang"] == "c" and a == b else 0
        nxt = next((i for i in range(b + 1, len(lines) + 1) if lines[i - 1].strip() and i not in com), None)
        prv = next((i for i in range(a - 1, 0, -1) if lines[i - 1].strip() and (i not in com or i in own)), None)
        yield a, b, text, trailing, nxt, prv


def attach(f):
    """Comment -> innermost function and the fork it explains, by position."""
    funcs = [x for x in f["funcs"] if x["func"]["qual"] != "<module>"]
    for a, b, text, trailing, nxt, prv in comment_blocks(f):
        if a == 1 or "Copyright" in text or "shellcheck" in text and "\n" not in text:
            continue
        inside = [x for x in funcs if x["func"]["line"] <= a <= x["func"]["end"]]
        above = [x for x in funcs if x["func"]["line"] == nxt]
        x = min(inside, key=lambda x: x["func"]["end"] - x["func"]["line"]) if inside else above[0] if above else f["funcs"][-1]
        rel, o = "function", None
        cands = [r for r in x["branches"] if r["kind"] not in ("bool-and", "bool-or", "comp-if", "expansion")]
        for want, line in ((("trailing", a),) if trailing else (("before", nxt), ("arm", prv))):
            hit = [r for r in cands if (r["end"] if want == "arm" else r["line"]) == line]
            if hit:
                rel, o = want, hit[-1 if want == "arm" else 0]["ord"]
                break
        else:
            hit = [r for r in x["branches"] if r["line"] <= a <= r["end"]]
            if hit:
                rel, o = "inside", hit[-1]["ord"]
        yield x["func"]["qual"], o, rel, a, b, text


SCHEMA = """
create table meta(key text primary key, value text);
create table file(path text primary key, lang text, lines int, sha text, status text);
create table func(id text primary key, path text, qual text, kind text, lang text, line int, end int, cls text,
  params text, doc text, decorators text, sha text, def_guards text, unreachable text, n_branch int);
create table class(id text primary key, path text, qual text, line int, end int, bases text, doc text);
create table node(func text, n int, kind text, line int, end int, primary key(func, n));
create table edge(func text, src int, dst int, label text);
create table branch(id text primary key, func text, ord int, kind text, line int, end int, cond text, full text,
  node int, arms text, guards text, parent text, parent_arm text, sha text);
create table branch_eapi(branch text, eapi text, outcome text);
create table branch_eapi_info(branch text primary key, attrs text, subject text, origin text);
create table call(func text, line int, target text, kind text, args text, node int, guard text, guard_arm text,
  callee text, how text);
create table exit(func text, line int, kind text, text text, node int, guard text, guard_arm text);
create table comment(id integer primary key, path text, func text, branch text, rel text, line int, end int, text text);
create table blame(path text, line int, sha text, primary key(path, line));
create table commits(sha text primary key, date text, subject text, body text);
create table bugref(bug int, source text, path text, func text, branch text, line int, commit_sha text);
create table eapi_attr(lang text, name text, eapi text, value int);
create table bug(id int primary key, summary text, status text, resolution text, product text, component text,
  created text, description text);
create table bug_comment(bug int, n int, time text, text text, primary key(bug, n));
create table card(func text primary key, sha text, model text, status text, purpose text, json text);
create table reason(branch text, func text, reason text, source text, ref text, quote text, verified int, note text);
create table suspect(id integer primary key, func text, branch text, line int, claim text, evidence text, model text,
  verdict text, verdict_model text, verdict_note text);
"""
INDEX = """
create index i1 on branch(func); create index i2 on call(func); create index i3 on call(callee);
create index i4 on comment(func); create index i5 on bugref(bug); create index i6 on edge(func);
create index i7 on branch_eapi(branch); create index i8 on bugref(func); create index i9 on exit(func);
"""


def origin(subject, func, lang):
    """Where the EAPI under test comes from. Deliberately conservative."""
    s = " ".join(subject)
    if lang == "shell":
        return "ebuild being run (EAPI in the phase environment)"
    if re.search(r"profile|user_config|parent", s, re.I) or re.search(r"LocationsManager|_read_profile|grab.*prof", func):
        return "profile"
    if re.search(r"\brepo", s):
        return "repository"
    if re.search(r"pkg\.|\bpkg\b|_metadata|metadata\[|settings\[|configdict|mysettings", s):
        return "package"
    return "caller"


def main():
    t0 = time.time()
    commit = sys.argv[1] if len(sys.argv) > 1 else COMMIT
    commit = git("rev-parse", commit + "^{commit}", text=True).strip()
    root = checkout(commit)
    attrs, preds, _, deprecated = eapi.python_table(root)
    shell = eapi.shell_table(root)
    init(attrs, preds, shell)
    files, skipped = sources(root, commit)
    jobs = min(12, os.cpu_count() or 4)
    with cf.ProcessPoolExecutor(jobs, initializer=init, initargs=(attrs, preds, shell)) as ex:
        parsed = list(ex.map(parse, [(root, p, l) for p, l in files], chunksize=4))
    print(f"parsed {len(parsed)} files in {time.time() - t0:.1f}s")
    with cf.ThreadPoolExecutor(jobs) as ex:
        blames = dict(ex.map(blame, [(commit, p) for p, _ in files]))
    print(f"blame done at {time.time() - t0:.1f}s")
    log = git("log", "--format=%H%x1f%cs%x1f%s%x1f%b%x1e", commit, text=True)
    commits = {r[0]: r for r in (x.strip("\n").split("\x1f") for x in log.split("\x1e")) if len(r) == 4}

    keep = {}
    if os.path.exists(DB):  # downloaded bugs survive a rebuild
        old = sqlite3.connect(DB)
        for t in ("bug", "bug_comment"):
            keep[t] = old.execute(f"select * from {t}").fetchall()
        old.close()
    tmp = DB + ".new"
    if os.path.exists(tmp):
        os.unlink(tmp)
    db = sqlite3.connect(tmp)
    db.executescript(SCHEMA)
    rows = collections.defaultdict(list)
    J = lambda x: json.dumps(x, ensure_ascii=False)  # noqa: E731
    names = Names(parsed)
    for f in parsed:
        p = f["path"]
        rows["file"].append((p, f["lang"], f["text"].count("\n"), f.get("sha"),
                             f.get("failed") or ("parse errors at lines " + J(sorted(set(f["errors"]))) if f.get("errors") else "ok")))
        for q, c in f.get("classes", {}).items():
            rows["class"].append((f"{p}::{q}", p, q, c["line"], c["end"], J(c["bases"]), c["doc"]))
        for x in f["funcs"]:
            d = x["func"]
            fid = f"{p}::{d['qual']}"
            rows["func"].append((fid, p, d["qual"], d["kind"], d["lang"], d["line"], d["end"], d.get("cls"),
                                 J(d.get("params")), d.get("doc"), J(d.get("decorators")), d["sha"],
                                 J(d.get("def_guards") or []), J(d["unreachable"]), len(x["branches"])))
            rows["node"] += [(fid, i, n["kind"], n["line"], n.get("end", n["line"])) for i, n in enumerate(x["nodes"])]
            rows["edge"] += [(fid, *e) for e in x["edges"]]
            B = lambda g: (f"{fid}#{g[0]}", g[1]) if g and g[0] is not None else (None, None)  # noqa: E731,B023
            for b in x["branches"]:
                bid = f"{fid}#{b['ord']}"
                rows["branch"].append((bid, fid, b["ord"], b["kind"], b["line"], b["end"], b["cond"], b["full"], b["node"],
                                       J(b["arms"]), J(b["guards"]), *B(b["guards"][-1] if b["guards"] else None), sha(b["kind"] + b["cond"])))
                e = b["eapi"]
                if e:
                    rows["branch_eapi"] += [(bid, k, {True: "true", False: "false", None: "depends"}.get(v, v)
                                             if not isinstance(v, str) else v) for k, v in e["map"].items()]
                    rows["branch_eapi_info"].append((bid, J(e["attrs"]), J(e["subject"]), origin(e["subject"], fid, d["lang"])))
            for c in x["calls"]:
                if c["kind"] in ("source", "dynamic"):
                    tg, how = [], c["kind"]
                    m = re.search(r"([\w.-]+\.sh)\b", c["target"])
                    if c["kind"] == "source" and m and m[1] in names.helpers:
                        tg, how = [names.helpers[m[1]]], "source"
                elif c["kind"] == "defines":
                    tg, how = [(p, c["target"])], "defines"
                elif d["lang"] == "python":
                    tg, how = names.python(f, d, c["target"])
                elif d["lang"] == "shell":
                    tg, how = names.sh(f, d, c["target"])
                else:
                    t = names.cfun.get(c["target"])
                    tg, how = ([t], "local") if t else ([], "external")
                if c["kind"] == "ref" and (not tg or how in ("by-name", "unique-name") or tg[0][1].startswith("class ")):
                    continue
                for t in tg or [None]:
                    rows["call"].append((fid, c["line"], c["target"][:200], c["kind"], c.get("args"), c["node"], *B(c["guard"]),
                                         f"{t[0]}::{t[1]}" if t else None, how))
            rows["exit"] += [(fid, e["line"], e["kind"], e["text"], e["node"], *B(e["guard"])) for e in x["exits"]]
            if d.get("doc"):
                rows["bugref"] += [(n, "docstring", p, fid, None, d["line"], None) for n in bugs(d["doc"])]
        for q, o, rel, a, b, text in attach(f) if f["funcs"] else ():
            fid = f"{p}::{q}"
            bid = f"{fid}#{o}" if o is not None else None
            rows["comment"].append((None, p, fid, bid, rel, a, b, text))
            rows["bugref"] += [(n, "comment", p, fid, bid, a, None) for n in bugs(text)]
        rows["blame"] += [(p, i, s) for i, s in enumerate(blames[p], 1)]
        seen = set()
        for x in f["funcs"]:
            fid = f"{p}::{x['func']['qual']}"
            for b in x["branches"]:
                s = blames[p][b["line"] - 1] if b["line"] <= len(blames[p]) else None
                c = commits.get(s)
                if c:
                    for n in bugs(c[2] + "\n" + c[3]):
                        k = (n, fid, b["ord"])
                        if k not in seen:
                            seen.add(k)
                            rows["bugref"].append((n, "commit", p, fid, f"{fid}#{b['ord']}", b["line"], s))
    rows["file"] += [(p, None, None, None, "left out: " + why) for p, why in skipped]
    rows["commits"] = list(commits.values())
    for lang, table in (("python", attrs), ("shell", shell)):
        rows["eapi_attr"] += [(lang, n, e, v) for n, m in table.items() for e, v in m.items()]
    rows.update(keep)
    for t, rs in rows.items():
        if rs:
            db.executemany(f"insert into {t} values({','.join('?' * len(rs[0]))})", rs)
    db.executemany("insert into meta values(?,?)", [
        ("commit", commit), ("describe", git("describe", "--tags", commit, text=True).strip()),
        ("deprecated_eapis", J(deprecated)), ("eapi_columns", J(eapi.COLUMNS))])
    db.executescript(INDEX)
    db.commit()
    db.close()
    os.replace(tmp, DB)
    print(f"{DB} written in {time.time() - t0:.1f}s; " + ", ".join(f"{k} {len(v)}" for k, v in rows.items()))


if __name__ == "__main__":
    main()
