"""Shell front end, on top of the JSON syntax tree of shfmt."""
import fnmatch
import json
import os
import re
import subprocess
import sys

from .cfg import Func, t_and, t_not
from .eapi import COLUMNS, EAPIS

SHFMT = os.path.join(os.path.dirname(os.path.abspath(sys.executable)), "shfmt")
PRED = {}
ALT = {":-": "default if unset or empty", "-": "default if unset", ":=": "assign if unset or empty",
       "=": "assign if unset", ":+": "alternative if set and not empty", "+": "alternative if set",
       ":?": "abort if unset or empty", "?": "abort if unset"}
EAPI_WORD = re.compile(r'^"?\$\{?EAPI(:?-0?\}?|\})?"?$')


class SB:
    def __init__(self, fx, qual, kind, line, end, src, stmts, guards=()):
        self.fx, self.qual = fx, qual
        self.f = Func(fx.path, qual, kind, line, end, src, lang="shell", def_guards=[list(g) for g in guards])
        fr = [(0, "next")]
        for s in stmts:
            fr = self.run(s, fr)
        fx.out.append(self.f.done(fr))

    def t(self, o):
        return self.fx.raw[o["Pos"]["Offset"]:o["End"]["Offset"]].decode(errors="replace").rstrip("; \n")

    def lit(self, w):
        """The word as plain text, or None when it is not a constant."""
        out = ""
        for p in (w or {}).get("Parts", []):
            if p["Type"] in ("Lit", "SglQuoted"):
                out += p.get("Value", "")
            elif p["Type"] == "DblQuoted" and all(q["Type"] == "Lit" for q in p.get("Parts", [])):
                out += "".join(q["Value"] for q in p.get("Parts", []))
            else:
                return None
        return out

    # --- EAPI ----------------------------------------------------------
    def eapi(self, o):
        names, subj = set(), set()

        def pattern(word, pat, neg):
            if not EAPI_WORD.match(word) or not re.fullmatch(r'"?[\w\[\]\-.*]+"?', pat):
                return None
            names.add("literal")
            subj.add("EAPI")
            pat = pat.strip('"')
            return {c: (fnmatch.fnmatchcase(c, pat) != neg) if c in EAPIS else None for c in COLUMNS}

        def ev(o):
            if o is None:
                return None
            if "Cmd" in o or "Negated" in o:
                r = ev(o.get("Cmd"))
                return t_not(r) if o.get("Negated") else r
            ty = o.get("Type")
            if ty == "CallExpr" and o.get("Args"):
                n = self.lit(o["Args"][0])
                if n in PRED:
                    names.add(n)
                    subj.add(self.t(o["Args"][1]) if len(o["Args"]) > 1 else "EAPI")
                    return dict(PRED[n])
            elif ty == "BinaryCmd" and o["Op"] in ("&&", "||"):
                return t_and([ev(o["X"]), ev(o["Y"])], o["Op"] == "&&")
            elif ty == "BinaryTest":
                if o["Op"] in ("&&", "||"):
                    return t_and([ev(o["X"]), ev(o["Y"])], o["Op"] == "&&")
                if o["Op"] in ("==", "=", "!="):
                    return pattern(self.t(o["X"]), self.t(o["Y"]), o["Op"] == "!=")
            elif ty == "UnaryTest" and o["Op"] == "!":
                return t_not(ev(o["X"]))
            elif ty in ("TestClause", "ParenTest"):
                return ev(o["X"])
            elif ty == "Block" and len(o["Stmts"]) == 1:
                return ev(o["Stmts"][0])
            return None

        m = ev(o)
        return dict(map=m, attrs=sorted(names), subject=sorted(subj)) if m else None

    # --- words ---------------------------------------------------------
    def words(self, o, fr, skip=()):
        """Forks and command substitutions inside a command. Returns the frontier."""
        f = self.f
        if isinstance(o, list):
            for x in o:
                fr = self.words(x, fr)
            return fr
        if not isinstance(o, dict):
            return fr
        ty = o.get("Type")
        if ty in ("CmdSubst", "ProcSubst"):
            return self.sub(o.get("Stmts", []), fr)
        if ty == "ParamExp" and (o.get("Exp") or {}).get("Op") in ALT:
            op = o["Exp"]["Op"]
            f.branch("expansion", o["Pos"]["Line"], o["End"]["Line"], self.t(o), None,
                     ["value", ALT[op]])
            if op in ("?", ":?"):
                f.exit_(o["Pos"]["Line"], "exit", self.t(o), None)
        if ty in ("BinaryTest", "BinaryArithm") and o.get("Op") in ("&&", "||"):
            f.branch("bool-and" if o["Op"] == "&&" else "bool-or", o["Pos"]["Line"], o["End"]["Line"], self.t(o), None,
                     [self.t(o["X"])[:160], self.t(o["Y"])[:160]], self.eapi(o))
        if ty == "BinaryArithm" and o.get("Op") == "?":
            f.branch("ternary", o["Pos"]["Line"], o["End"]["Line"], self.t(o), None, ["true", "false"])
        for k, v in o.items():
            if k not in ("Pos", "End", "Comments", "Cmd", "Stmts") and k not in skip and isinstance(v, (dict, list)):
                fr = self.words(v, fr)
        return fr

    def sub(self, stmts, fr):
        sc = {"t": "subshell", "out": []}
        self.f.scopes.append(sc)
        for s in stmts:
            fr = self.run(s, fr)
        self.f.scopes.pop()
        return fr + sc["out"]

    # --- statements ----------------------------------------------------
    def many(self, stmts, fr):
        for s in stmts or []:
            fr = self.run(s, fr)
        return fr

    def arm(self, o, arm, stmts, fr):
        self.f.guards.append((o, arm))
        self.f.open = None
        fr = self.many(stmts, fr)
        self.f.guards.pop()
        self.f.open = None
        return fr

    def redirs(self, s, fr):
        return self.words(s.get("Redirs") or [], fr)

    def cond(self, s, fr, kind, full):
        """Run ``s`` for its status: (frontier on success, on failure, [branches])."""
        c = s.get("Cmd") or {}
        ty = c.get("Type")
        neg = s.get("Negated")
        if ty == "BinaryCmd" and c["Op"] in ("&&", "||"):
            s1, f1, b1 = self.cond(c["X"], fr, kind, full)
            isand = c["Op"] == "&&"
            self.f.guards.append((b1[-1] if b1 else None, "ok" if isand else "fail"))
            s2, f2, b2 = self.cond(c["Y"], s1 if isand else f1, kind, full)
            self.f.guards.pop()
            ok, no = (s2, f1 + f2) if isand else (s1 + s2, f2)
            b = b1 + b2
        elif ty == "Block":
            fr = self.many(c["Stmts"][:-1], fr)
            ok, no, b = self.cond(c["Stmts"][-1], fr, kind, full)
        else:
            fr = self.redirs(s, fr)
            fr2, term, _ = self.simple(s, fr)
            if term:
                return [], [], []
            n = self.f.node(fr2, kind, s["Pos"]["Line"], s["End"]["Line"])
            text = self.t(s)
            o = self.f.branch(kind, s["Pos"]["Line"], s["End"]["Line"], text, n, ["ok", "fail"],
                              self.eapi(s), full if full != text else None)
            ok, no, b = [(n, "ok")], [(n, "fail")], [o]
            neg = False if ty != "X" and text.startswith("!") else neg
            return ok, no, b
        return (no, ok, b) if neg else (ok, no, b)

    def run(self, s, fr):
        f = self.f
        c = s.get("Cmd")
        if c is None:
            fr = self.redirs(s, fr)
            return fr
        ty = c["Type"]
        line = s["Pos"]["Line"]
        if ty == "BinaryCmd" and c["Op"] in ("&&", "||"):
            fr = self.redirs(s, fr)
            isand = c["Op"] == "&&"
            ok, no, b = self.cond(c["X"], fr, "and" if isand else "or", self.t(s))
            g = (b[-1], "ok" if isand else "fail") if b else None
            if g:
                f.guards.append(g)
            f.open = None
            y = self.run(c["Y"], ok if isand else no)
            if g:
                f.guards.pop()
            f.open = None
            return y + (no if isand else ok)
        if ty == "IfClause":
            fr = self.redirs(s, fr)
            out, first, cl = [], True, c
            opened = 0
            while cl:
                if not cl.get("Cond"):
                    f.open = None
                    out += self.many(cl.get("Then"), fr)
                    fr = []
                    break
                fr = self.many(cl["Cond"][:-1], fr)
                last = cl["Cond"][-1]
                ok, no, b = self.cond(last, fr, "if" if first else "elif", self.t(last))
                o = b[-1] if b else None
                out += self.arm(o, "ok", cl.get("Then"), ok)
                f.guards.append((o, "fail"))
                opened += 1
                fr, first, cl = no, False, cl.get("Else")
            for _ in range(opened):
                f.guards.pop()
            f.open = None
            return out + fr
        if ty == "WhileClause":
            fr = self.redirs(s, fr)
            kind = "until" if c.get("Until") else "while"
            head = f.node(fr, "loop", line)
            sc = {"t": "loop", "break": [], "continue": []}
            f.scopes.append(sc)
            fr = self.many(c["Cond"][:-1], [(head, "next")])
            last = c["Cond"][-1]
            forever = self.t(last).strip() in ("true", ":")
            ok, no, b = ([(head, "ok")], [], [f.branch(kind, line, line, self.t(last), head, ["ok"])]) if forever \
                else self.cond(last, fr, kind, self.t(last))
            if c.get("Until"):
                ok, no = no, ok
            fr = self.arm(b[-1] if b else None, "fail" if c.get("Until") else "ok", c.get("Do"), ok)
            f.scopes.pop()
            f.connect(fr + sc["continue"], head)
            return no + sc["break"]
        if ty == "ForClause":
            fr = self.redirs(s, fr)
            fr = self.words(c["Loop"], fr)
            text = self.t(c["Loop"])
            n = f.node(fr, "for", line)
            o = f.branch("for", line, line, text, n, ["item", "exhausted"])
            sc = {"t": "loop", "break": [], "continue": []}
            f.scopes.append(sc)
            fr = self.arm(o, "item", c.get("Do"), [(n, "item")])
            f.scopes.pop()
            f.connect(fr + sc["continue"], n)
            return [(n, "exhausted")] + sc["break"]
        if ty == "CaseClause":
            fr = self.redirs(s, fr)
            fr = self.words(c["Word"], fr)
            n = f.node(fr, "case", line)
            word = self.t(c["Word"])
            labels = ["|".join(self.t(p) for p in i["Patterns"]) for i in c.get("Items", [])]
            em = None
            if EAPI_WORD.match(word):
                em = {e: next((l for l in labels if any(fnmatch.fnmatchcase(e, p) for p in l.split("|"))), None) for e in EAPIS}
                em = dict(map=em, attrs=["literal"], subject=["EAPI"])
            o = f.branch("case", line, line, word, n, labels, em)
            out, fall = [], []
            for i, l in zip(c.get("Items", []), labels):
                fr = self.arm(o, l, i.get("Stmts"), [(n, l)] + fall)
                fall = []
                if i["Op"] == ";&":
                    fall = fr
                elif i["Op"] == ";;&":
                    fall, out = fr, out + fr
                else:
                    out += fr
            return out + ([] if "*" in labels else [(n, "no match")])
        if ty == "FuncDecl":
            name = c["Name"]["Value"]
            q = self.fx.qual(name)
            n = f.block(fr, line, line)
            f.call(line, q, "defines", n)
            body = c["Body"]
            inner = body["Cmd"]
            SB(self.fx, q, "function", s["Pos"]["Line"], s["End"]["Line"], self.t(s),
               inner["Stmts"] if inner["Type"] == "Block" and not body.get("Redirs") else [body], f.guards)
            return [(n, "next")]
        fr = self.redirs(s, fr)
        fr, term, n = self.simple(s, fr)
        return [] if term else fr

    def simple(self, s, fr):
        """A command that is not a list: (frontier, terminates, node)."""
        f = self.f
        c = s.get("Cmd") or {}
        ty = c.get("Type")
        line, end = s["Pos"]["Line"], s["End"]["Line"]
        if ty == "Block":
            return self.many(c["Stmts"], fr), False, None
        if ty == "Subshell":
            return self.sub(c["Stmts"], fr), False, None
        if ty == "BinaryCmd":
            fr = self.sub([c["X"]], fr)
            return self.sub([c["Y"]], fr), False, None
        if ty in ("IfClause", "WhileClause", "ForClause", "CaseClause", "FuncDecl"):
            return self.run(dict(s, Redirs=None), fr), False, None
        if ty in ("TimeClause", "CoprocClause") and c.get("Stmt"):
            return self.run(c["Stmt"], fr), False, None
        fr = self.words(c, fr)
        n = f.block(fr, line, end)
        nxt = [(n, "next")]
        if ty != "CallExpr" or not c.get("Args"):
            return nxt, False, n
        args = c["Args"]
        name = self.lit(args[0])
        if name is None:
            f.call(line, self.t(args[0]), "dynamic", n)
            return nxt, False, n
        rest = [self.t(a) for a in args[1:]]
        if name in ("command", "builtin", "exec", "nonfatal", "eval", "trap", "env", "time") and len(args) > 1:
            inner = next((self.lit(a) for a in args[1:] if (self.lit(a) or "-")[0] not in "-"), None)
            if inner:
                f.call(line, inner.split()[0] if inner.split() else inner, "via " + name, n)
        f.call(line, name, "call", n, args=" ".join(rest)[:200])
        if name in ("source", ".") and rest:
            f.call(line, rest[0], "source", n)
        if name in ("return", "exit", "break", "continue"):
            if name in ("return", "exit"):
                f.exit_(line, name, " ".join(rest), n)
            f.jump(name, [(n, name)], int(rest[0]) if name in ("break", "continue") and rest and rest[0].isdigit() else 1)
            f.open = None
            return [], True, n
        if name == "die" and "-n" not in rest[:1]:
            f.exit_(line, "die", " ".join(rest), n)
            f.jump("die", [(n, "die")])
            f.open = None
            return [], True, n
        return nxt, False, n


class FileX:
    def __init__(self, path, raw):
        self.path, self.raw, self.out, self.names, self.comments = path, raw, [], {}, []
        r = subprocess.run([SHFMT, "-ln", "bash", "--to-json"], input=raw, capture_output=True, check=True)
        tree = json.loads(r.stdout)
        self.collect(tree)
        SB(self, "<module>", "module", 1, raw.count(b"\n") + 1, raw, tree.get("Stmts", []))

    def collect(self, o):
        todo = [o]
        while todo:
            o = todo.pop()
            if isinstance(o, list):
                todo += o
            elif isinstance(o, dict):
                if "Hash" in o:
                    self.comments.append((o["Pos"]["Line"], "#" + o.get("Text", "")))
                todo += [v for v in o.values() if isinstance(v, (dict, list))]

    def qual(self, q):
        self.names[q] = self.names.get(q, 0) + 1
        return q if self.names[q] == 1 else f"{q}~{self.names[q]}"


def extract(path, raw):
    fx = FileX(path, raw)
    return dict(path=path, lang="shell", funcs=fx.out, comments=sorted(set(fx.comments)))
