"""Reasons for the forks, written by a model and checked by this program.

    python -m atlas.cards packets PATH_PREFIX...   write work/NN.md
    python -m atlas.cards check NN                 check work/NN.json (the writer runs this too)
    python -m atlas.cards load MODEL [REVIEWER]               store all valid answers in cards/*.jsonl
    python -m atlas.cards import                   cards/*.jsonl -> atlas.db (after each build)
    python -m atlas.cards show bug N | commit SHA | func ID
"""
import collections
import glob
import json
import os
import re
import sqlite3
import sys

from .build import DB, ROOT, checkout

WORK, CARDS = os.path.join(ROOT, "work"), os.path.join(ROOT, "cards")
PMS = os.environ.get("ATLAS_PMS", os.path.join(ROOT, "..", "portuale", "3rdparty", "gentoo", "proj", "pms"))
MUST = {"if", "elif", "while", "until", "and", "or", "try", "try-finally", "suppress", "ternary", "match", "case", "switch",
        "goto", "do", "assert"}
MOVE = re.compile(r"\b(split|move|migration|sanitiz|reformat|black|rename|pyupgrade|tabs|whitespace)\b", re.I)
TYPES = {"comment", "docstring", "commit", "bug", "pms", "code"}
db = sqlite3.connect(DB)
q = lambda s, *a: db.execute(s, a).fetchall()  # noqa: E731
SRC = checkout(q("select value from meta where key='commit'")[0][0])


def norm(t):
    t = re.sub(r"(?m)^\s*(#|//|\*)+ ?", " ", t)
    return re.sub(r"[\s#]+", " ", t).strip().lower()


def lines_of(path):
    with open(os.path.join(SRC, path), encoding="utf-8", errors="replace") as f:
        return f.read().split("\n")


def bug_text(n, limit=None, comments=2):
    r = q("select summary, status, resolution, component from bug where id=?", n)
    if not r or r[0][0] is None:
        return f"bug {n}: not available"
    out = [f"bug {n}: {r[0][0]} [{r[0][1]} {r[0][2] or ''}; {r[0][3]}]"]
    for c, t in q("select n, text from bug_comment where bug=? order by n", n)[:comments]:
        out.append(f"  c{c}: " + (t if limit is None else t[:limit] + (" […]" if len(t) > limit else "")).replace("\n", "\n      "))
    return "\n".join(out)


def packets(prefixes):
    os.makedirs(WORK, exist_ok=True)
    groups = []  # outermost function with everything nested in it
    for p in prefixes:
        rows = q("select id, path, line, end, qual, n_branch from func where path like ? and kind != 'module' order by path, line, end desc", p + "%")
        for r in rows:
            g = groups[-1] if groups else None
            if g and g[0][1] == r[1] and r[3] <= g[0][3]:
                g.append(r)
            else:
                groups.append([r])
    packs, size = [[]], 0
    for g in groups:
        text = render(g)
        if size and size + len(text) > 62000:
            packs.append([])
            size = 0
        packs[-1].append(text)
        size += len(text)
    for i, p in enumerate(packs, 1):
        with open(os.path.join(WORK, f"{i:02}.md"), "w") as f:
            f.write("\n".join(p))
        print(f"{i:02}: {len(p)} blocks, {sum(map(len, p))} chars")


def render(g):
    path, a, b = g[0][1:4]
    src = lines_of(path)
    out = [f"\n===== {path} lines {a}-{b} =====", "```"]
    out += [f"{i}: {src[i - 1]}" for i in range(a, b + 1)] + ["```"]
    shas, bugset = collections.defaultdict(set), set()
    for fid, _, la, lb, qual, nb in g:
        out.append(f"FUNCTION {fid}")
        for o, bid, kind, ln, cond, arms in q("select ord, id, kind, line, cond, arms from branch where func=? order by ord", fid):
            must = kind in MUST and arms != '["true"]'
            e = q("select eapi, outcome from branch_eapi where branch=?", bid)
            by = collections.defaultdict(list)
            for k, v in e:
                by[v].append(k)
            if must or e:
                out.append(f"  fork {o} {'REQUIRED' if must else 'optional'} line {ln} {kind}: {cond[:150]}" +
                           (" | EAPI: " + "; ".join(f"{v} for {','.join(k)}" for v, k in by.items()) if e else ""))
            for (s,) in q("select sha from blame where path=? and line=?", path, ln):
                shas[s].add(f"{o}" if len(g) == 1 else f"{qual.split('.')[-1]}#{o}")
        bugset |= {x[0] for x in q("select distinct bug from bugref where func=?", fid)}
    if shas:
        out.append("COMMITS that last changed the fork lines:")
    for s, ords in shas.items():
        d, sub, body = q("select date, subject, body from commits where sha=?", s)[0]
        body = re.sub(r"(?m)^(Signed-off-by|Reviewed-by|Acked-by|svn path|X-Gentoo-bug-url|Part-of|Closes|Tested-by|Co-authored).*\n?", "", body).strip()
        flag = " [code move or restyle: NOT a reason]" if MOVE.search(sub) else ""
        out.append(f"- {s[:12]} {d} forks {','.join(sorted(ords)[:12])}{flag}: {sub}" + ("" if flag else "\n    " + body[:900].replace("\n", "\n    ") if body else ""))
    for n in sorted(bugset):
        out.append("- " + bug_text(n, 700))
    return "\n".join(out) + "\n"


def evidence(src, func):
    """The text a source points at, or None when it does not exist."""
    t, ref = src.get("type"), str(src.get("ref", ""))
    path = func.split("::")[0]
    if t in ("comment", "docstring", "code"):
        m = re.search(r"\d+", ref)
        if not m:
            return None
        L, n = lines_of(path), int(m[0])
        if not 0 < n <= len(L):
            return None
        if t == "code":
            return "\n".join(L[max(0, n - 4):n + 12])
        if t == "comment":
            c = q("select text from comment where path=? and line-3 <= ? and end+3 >= ?", path, n, n)
            return "\n".join(x[0] for x in c) or None
        d = q("select doc from func where path=? and doc is not null and line <= ? and end >= ? union "
              "select doc from class where path=? and doc is not null and line <= ? and end >= ?", path, n, n, path, n, n)
        return "\n".join(x[0] for x in d) or None
    if t == "commit":
        r = q("select subject || char(10) || body from commits where sha like ?", ref[:40] + "%") if re.fullmatch(r"[0-9a-f]{7,40}", ref) else []
        return r[0][0] if len(r) == 1 else None
    if t == "bug":
        m = re.search(r"\d{4,}", ref)
        return bug_text(int(m[0]), None, 999) if m and q("select 1 from bug where id=? and summary is not null", int(m[0])) else None
    if t == "pms":
        p = os.path.join(PMS, os.path.basename(ref))
        if not ref.endswith(".tex") or not os.path.exists(p):
            return None
        with open(p, encoding="utf-8") as f:
            return f.read()
    return None


def check_source(s, func):
    if s.get("type") not in TYPES:
        return f"unknown source type {s.get('type')!r}"
    ev = evidence(s, func)
    if ev is None:
        return f"{s['type']} {s.get('ref')!r} does not exist"
    quote = norm(str(s.get("quote", "")))
    if len(quote) < (4 if s["type"] == "code" else 12):
        return "quote missing or too short"
    if not all(p.strip() in norm(ev) for p in quote.split("[...]")):
        return f"quote not found verbatim in {s['type']} {s['ref']}: {s['quote'][:90]!r}"
    if s["type"] == "commit" and MOVE.search(ev.split("\n")[0]):
        return f"commit {s['ref']} only moves or restyles code: not a reason"
    return None


def words(t):
    return set(re.findall(r"[a-z]{3,}", t.lower())) - {"the", "and", "not", "for", "that", "with", "this", "when", "without"}


def warnings(card):
    """Signs of a poor reason that a program can see. (fork, message)"""
    fid = card["func"]
    path, a, b = q("select path, line, end from func where id=?", fid)[0]
    where = {str(o): (l, e, c) for o, l, e, c in q("select ord, line, end, cond from branch where func=?", fid)}
    first = {}
    for o, v in (card.get("forks") or {}).items():
        why, src = v.get("why"), v.get("src") or []
        if not why or o not in where:
            continue
        line, end, cond = where[o]
        if norm(why) in first:
            yield o, f"same reason as fork {first[norm(why)]}: explain this fork"
        first.setdefault(norm(why), o)
        if src and all(s["type"] == "code" for s in src) and not re.search(
                r"without|otherwise|would|because|since|so that|must|cannot|needs?\b|wrong|fail|crash|avoid|prevent|keep", why, re.I):
            yield o, "says what the code does, not what goes wrong without the fork"
        for s in src:
            n = re.search(r"\d+", str(s["ref"]))
            if s["type"] == "comment" and n and not line - 12 <= int(n[0]) <= end + 12:
                yield o, f"comment at line {n[0]} is far from the fork at line {line}: is it about this fork?"
            if s["type"] == "commit":
                body = q("select body from commits where sha like ?", s["ref"] + "%")[0][0]
                if len(re.sub(r"(?m)^[\w-]+: .*$", "", body).strip()) < 20 and len(words(s["quote"]) & words(cond + why)) < 2:
                    yield o, f"commit {s['ref']} has only a title that does not mention this fork"
        m = dict(q("select eapi, outcome from branch_eapi where branch=?", f"{fid}#{o}"))
        if re.search(r"EAPI (is )?None|no EAPI|permissive", why) and "None" not in m and not re.search(r"\bNone\b|eapi", cond):
            yield o, "talks about a missing EAPI, but this fork does not test the EAPI: check the EAPI table"


def check(name, quiet=False):
    with open(os.path.join(WORK, name + ".md")) as f:
        ids = re.findall(r"(?m)^FUNCTION (.+)$", f.read())
    errs = []
    try:
        with open(os.path.join(WORK, name + ".json")) as f:
            cards = json.load(f)
        by = {c["func"]: c for c in cards}
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("cannot read the answer:", repr(e))
        return None
    for i in set(by) - set(ids):
        errs.append(f"{i}: not in this packet")
    stats = collections.Counter()
    for i in ids:
        c = by.get(i)
        if c is None:
            errs.append(f"{i}: card missing")
            continue
        if len(c.get("purpose") or "") < 15:
            errs.append(f"{i}: purpose missing")
        for s in c.get("src") or []:
            e = check_source(s, i)
            if e:
                errs.append(f"{i}: {e}")
        known = {str(o): (k, a) for o, k, a in q("select ord, kind, arms from branch where func=?", i)}
        forks = c.get("forks") or {}
        for o, (k, a) in known.items():
            if k in MUST and a != '["true"]' and o not in forks:
                errs.append(f"{i} fork {o}: missing")
        for o, v in forks.items():
            if o not in known:
                errs.append(f"{i} fork {o}: no such fork")
                continue
            if v.get("why") is None:
                stats["unknown"] += 1
                continue
            if not v.get("src"):
                errs.append(f"{i} fork {o}: a reason needs a source, or why must be null")
            for s in v.get("src") or []:
                e = check_source(s, i)
                stats[s.get("type")] += 1
                if e:
                    errs.append(f"{i} fork {o}: {e}")
        for s in c.get("suspects") or []:
            if not all(k in s for k in ("line", "claim", "scenario")):
                errs.append(f"{i}: a suspect needs line, claim, scenario")
    if not quiet:
        warn = [f"warning {i} fork {o}: {m}" for i in ids if i in by for o, m in warnings(by[i])]
        print("\n".join(warn[:80]), f"\n{len(warn)} warnings: fix the reason, or set why to null, unless the warning is mistaken")
        print("\n".join(errs[:60]) or "ALL CHECKS PASSED", f"\n{len(errs)} errors; {len(by)}/{len(ids)} cards; sources {dict(stats)}")
    return None if errs else [by[i] for i in ids]


def reviews():
    """Verdicts of the reviewing model: {(func, fork): row}, {(func, index): row}."""
    def rd(n):
        p = os.path.join(WORK, n)
        if not os.path.exists(p):
            return []
        with open(p) as f:
            return json.load(f)
    forks = {(r["func"], str(r["fork"])): r for r in rd("review_sample.json")}
    where = {r["id"]: r for r in rd("review_suspects_in.json")}
    sus = {(where[r["id"]]["func"], where[r["id"]]["idx"]): dict(where[r["id"]], **r) for r in rd("review_suspects.json")}
    return forks, sus


def apply_reviews(c, forks, sus, by):
    for o, v in (c.get("forks") or {}).items():
        r = forks.get((c["func"], o))
        if r:
            v["review"] = f"{r['verdict']} ({by})" + (f": {r['note']}" if r.get("note") else "")
            if r["verdict"] == "wrong":  # a refuted reason is not kept as a reason
                v["refuted"], v["why"], v["src"] = v.get("why"), None, []
        elif v.get("why") and all(s["type"] == "code" for s in v.get("src") or []):
            v["review"] = "not verified"
    out = list(c.get("suspects") or [])
    extra = sus.get((c["func"], None))
    if extra:
        out.append({k: extra[k] for k in ("line", "claim", "scenario")})
    for i, s in enumerate(out):
        r = sus.get((c["func"], i if i < len(c.get("suspects") or []) else None))
        if r:
            s.update(verdict=r["verdict"], verdict_model=by, verdict_note=f"{r['note']} Reach: {r.get('reach')}")
    c["suspects"] = out
    return c


def load(model, by=None):
    os.makedirs(CARDS, exist_ok=True)
    rf, rs = reviews() if by else ({}, {})
    out = collections.defaultdict(dict)
    for f in glob.glob(os.path.join(CARDS, "*.jsonl")):
        with open(f) as h:
            for line in h:
                c = json.loads(line)
                out[os.path.basename(f)][c["func"]] = c
    n = 0
    for p in sorted(glob.glob(os.path.join(WORK, "??.json"))):
        name = os.path.basename(p)[:-5]
        cards = check(name, True)
        if cards is None:
            print(name, "rejected")
            continue
        for c in cards:
            c = apply_reviews(c, rf, rs, by) if by else c
            sha = q("select sha from func where id=?", c["func"])[0][0]
            out[c["func"].split("::")[0].replace("/", "%") + ".jsonl"][c["func"]] = dict(c, sha=sha, model=model)
            n += 1
    for f, cards in out.items():
        with open(os.path.join(CARDS, f), "w") as h:
            for k in sorted(cards):
                h.write(json.dumps(cards[k], ensure_ascii=False, sort_keys=True) + "\n")
    print(n, "cards stored")


def import_():
    for t in ("card", "reason", "suspect"):
        db.execute(f"delete from {t}")
    stale = 0
    for f in glob.glob(os.path.join(CARDS, "*.jsonl")):
        with open(f) as h:
            for line in h:
                c = json.loads(line)
                now = q("select sha from func where id=?", c["func"])
                ok = bool(now) and now[0][0] == c["sha"]
                stale += not ok
                db.execute("insert into card values(?,?,?,?,?,?)", (c["func"], c["sha"], c["model"], "ok" if ok else "stale", c["purpose"], line))
                for o, v in (c.get("forks") or {}).items():
                    for s in v.get("src") or [{}]:
                        db.execute("insert into reason values(?,?,?,?,?,?,?,?)", (f"{c['func']}#{o}", c["func"], v.get("why"),
                                   s.get("type", "unknown"), str(s.get("ref", "")), s.get("quote"), int(bool(s)), v.get("review")))
                for s in c.get("suspects") or []:
                    db.execute("insert into suspect values(null,?,?,?,?,?,?,?,?,?)", (c["func"], None, s["line"], s["claim"], s["scenario"],
                               c["model"], s.get("verdict"), s.get("verdict_model"), s.get("verdict_note")))
    db.commit()
    print(q("select count(*) from card")[0][0], "cards,", stale, "stale;", q("select count(*) from suspect")[0][0], "suspects")


def main():
    a = sys.argv[1:]
    if a[0] == "packets":
        packets(a[1:])
    elif a[0] == "check":
        return check(a[1]) is None
    elif a[0] == "load":
        load(*a[1:3])
    elif a[0] == "import":
        import_()
    elif a[:2] == ["show", "bug"]:
        print(bug_text(int(a[2]), None, 999))
    elif a[:2] == ["show", "commit"]:
        for r in q("select sha, date, subject, body from commits where sha like ?", a[2] + "%")[:3]:
            print(*r, sep="\n")
    elif a[:2] == ["show", "func"]:
        r = q("select id, path, line, end, qual, n_branch from func where id=?", a[2])
        print(render(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
