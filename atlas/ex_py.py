"""Python front end."""
import ast
import io
import re
import tokenize

from .cfg import Func, t_and, t_not
from .eapi import COLUMNS, EAPIS

FN = (ast.FunctionDef, ast.AsyncFunctionDef)


class Ctx:
    attrs = {}
    preds = {}


def lazy_imports(call):
    """Yield (local name, dotted target) for a portage lazyimport() call."""
    for a in call.args[1:]:
        if not (isinstance(a, ast.Constant) and isinstance(a.value, str)):
            continue
        mod, _, names = a.value.partition(":")
        if not names:
            mod, _, alias = mod.partition("@")
            yield (alias or mod.split(".")[0], mod if alias else mod.split(".")[0])
            continue
        for n in names.split(","):
            n, _, alias = n.strip().partition("@")
            if n:
                yield alias or n, f"{mod}.{n}"


def import_map(nodes, module, is_pkg):
    out = {}
    base = module.split(".") if is_pkg else module.split(".")[:-1]
    for n in nodes:
        if isinstance(n, ast.Import):
            for a in n.names:
                out[a.asname or a.name.split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
        elif isinstance(n, ast.ImportFrom):
            mod = n.module or ""
            if n.level:
                up = base[: len(base) - n.level + 1]
                mod = ".".join(up + ([mod] if mod else []))
            for a in n.names:
                out[a.asname or a.name] = f"{mod}.{a.name}"
        elif isinstance(n, ast.Call) and ast.unparse(n.func).endswith("lazyimport"):
            out.update(lazy_imports(n))
    return out


class FB:
    """Builds one function."""

    def __init__(self, fx, node, qual, kind, body, cls=None, extra=None):
        self.fx, self.cls = fx, cls
        line = getattr(node, "lineno", 1)
        if getattr(node, "decorator_list", None):
            line = min(line, *(d.lineno for d in node.decorator_list))
        end = getattr(node, "end_lineno", None) or len(fx.lines)
        self.f = Func(fx.path, qual, kind, line, end, "\n".join(fx.lines[line - 1:end]), lang="python",
                      cls=cls, **(extra or {}))
        self.qual = qual
        self.assigned = {}
        self.types = {}
        if kind != "module" and not isinstance(node, ast.Lambda):
            count = {}
            for n in fx.own(node):
                if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
                    k = n.targets[0].id
                    count[k] = count.get(k, 0) + 1
                    self.assigned[k] = n.value
                elif isinstance(n, (ast.For, ast.AugAssign, ast.AnnAssign)) and isinstance(n.target, ast.Name):
                    count[n.target.id] = 9
            a = node.args
            params = {x.arg for x in a.posonlyargs + a.args + a.kwonlyargs}
            self.assigned = {k: v for k, v in self.assigned.items() if count[k] == 1 and k not in params}
            for k, v in self.assigned.items():
                if isinstance(v, ast.Call) and isinstance(v.func, (ast.Name, ast.Attribute)):
                    self.types[k] = ast.unparse(v.func)
            for x in a.posonlyargs + a.args + a.kwonlyargs:
                if x.annotation is not None:
                    self.types[x.arg] = ast.unparse(x.annotation).strip("'\"")
            self.f.d["imports"] = import_map(fx.own(node), fx.module, fx.is_pkg)
        self.f.d["types"] = self.types
        fr = [(0, "next")]
        if isinstance(node, ast.Lambda):
            n = self.f.block(fr, node.lineno, node.end_lineno)
            self.expr(node.body, n)
            self.f.exit_(node.lineno, "return", self.src(node.body), n)
            fr = [(n, "return")]
        else:
            fr = self.stmts(body, fr)
        fx.out.append(self.f.done(fr))

    def src(self, n):
        if getattr(n, "end_lineno", None) is None:
            return ast.unparse(n)
        rows = self.fx.raw_lines[n.lineno - 1:n.end_lineno]
        rows[-1] = rows[-1][:n.end_col_offset]
        rows[0] = rows[0][n.col_offset:]
        return b"\n".join(rows).decode()

    # --- EAPI ----------------------------------------------------------
    def eapi(self, e, depth=0):
        """(map, attribute names, subjects) for a condition."""
        names, subj = set(), set()

        def ev(e, depth):
            if isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.Not):
                return t_not(ev(e.operand, depth))
            if isinstance(e, ast.BoolOp):
                return t_and([ev(v, depth) for v in e.values], isinstance(e.op, ast.And))
            if isinstance(e, ast.Name) and depth < 3 and e.id in self.assigned:
                return ev(self.assigned[e.id], depth + 1)
            if isinstance(e, ast.Call):
                fn = ast.unparse(e.func).split(".")[-1]
                if fn in Ctx.preds:
                    names.add(fn)
                    if e.args:
                        subj.add(ast.unparse(e.args[0]))
                    return dict(Ctx.preds[fn])
            if isinstance(e, ast.Attribute) and e.attr in Ctx.attrs:
                base = ast.unparse(e.value)
                if "eapi_attrs" in base:
                    names.add(e.attr)
                    v = e.value
                    if isinstance(v, ast.Name) and v.id in self.assigned:
                        v = self.assigned[v.id]
                    subj.add(ast.unparse(v.args[0]) if isinstance(v, ast.Call) and v.args else base)
                    return dict(Ctx.attrs[e.attr])
            if isinstance(e, ast.Compare) and len(e.ops) == 1:
                left = ast.unparse(e.left)
                if isinstance(e.ops[0], (ast.Is, ast.IsNot)) and re.search(r"(^|[._])eapi$", left) and \
                        isinstance(e.comparators[0], ast.Constant) and e.comparators[0].value is None:
                    names.add("literal")
                    subj.add(left)
                    return {c: (c == "None") == isinstance(e.ops[0], ast.Is) for c in COLUMNS}
                if re.search(r"eapi", left, re.I) and "attrs" not in left:
                    try:
                        v = ast.literal_eval(e.comparators[0])
                    except ValueError:
                        return None
                    vals = {str(x) for x in v} if isinstance(v, (tuple, list, set)) else {str(v)}
                    if not vals or not all(re.fullmatch(r"\d+(-pre\d*)?", x) for x in vals):
                        return None
                    op = e.ops[0]
                    if isinstance(op, (ast.In, ast.Eq, ast.NotIn, ast.NotEq)):
                        names.add("literal")
                        subj.add(left)
                        neg = isinstance(op, (ast.NotIn, ast.NotEq))
                        return {c: ((c in vals) != neg) if c in EAPIS else None for c in COLUMNS}
            return None

        m = ev(e, depth)
        return dict(map=m, attrs=sorted(names), subject=sorted(subj)) if m else None

    # --- expressions ---------------------------------------------------
    def expr(self, e, node):
        """Calls, references, lambdas and the forks inside an expression."""
        if e is None:
            return
        f = self.f
        if isinstance(e, ast.Lambda):
            q = f"{self.qual}.<lambda:{e.lineno}:{e.col_offset}>"
            f.call(e.lineno, q, "defines", node)
            FB(self.fx, e, q, "lambda", None, self.cls)
            return
        if isinstance(e, ast.BoolOp):
            op = "and" if isinstance(e.op, ast.And) else "or"
            f.branch("bool-" + op, e.lineno, e.end_lineno, self.src(e), node,
                     [self.src(v)[:160] for v in e.values], self.eapi(e))
        elif isinstance(e, ast.IfExp):
            o = f.branch("ternary", e.lineno, e.end_lineno, self.src(e.test), node, ["true", "false"], self.eapi(e.test))
            self.expr(e.test, node)
            for arm, v in (("true", e.body), ("false", e.orelse)):
                f.guards.append((o, arm))
                self.expr(v, node)
                f.guards.pop()
            return
        elif isinstance(e, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            for g in e.generators:
                for c in g.ifs:
                    f.branch("comp-if", c.lineno, c.end_lineno, self.src(c), node, ["keep", "skip"], self.eapi(c))
        elif isinstance(e, ast.Call):
            f.call(e.lineno, ast.unparse(e.func) if not isinstance(e.func, (ast.Call, ast.Lambda)) or
                   ast.unparse(e.func) == "super()" else squash_call(e.func), "call", node,
                   args="; ".join([ast.unparse(a) for a in e.args if re.search("eapi", ast.unparse(a), re.I)] +
                                  [f"{k.arg}={ast.unparse(k.value)}" for k in e.keywords if k.arg and "eapi" in k.arg])[:300] or None)
            if isinstance(e.func, ast.Attribute):
                self.expr(e.func.value, node)
            elif not isinstance(e.func, ast.Name):
                self.expr(e.func, node)
            for a in e.args:
                self.expr(a, node)
            for k in e.keywords:
                self.expr(k.value, node)
            return
        elif isinstance(e, (ast.Name, ast.Attribute)) and isinstance(e.ctx, ast.Load):
            f.call(e.lineno, ast.unparse(e), "ref", node)
            if isinstance(e, ast.Name) or isinstance(e.value, (ast.Name, ast.Attribute)):
                return
        for c in ast.iter_child_nodes(e):
            if isinstance(c, (ast.expr, ast.comprehension, ast.keyword)):
                self.expr(c, node)

    # --- statements ----------------------------------------------------
    def stmts(self, body, fr):
        for s in body:
            fr = self.stmt(s, fr)
        return fr

    def arm(self, o, arm, body, fr):
        self.f.guards.append((o, arm))
        self.f.open = None
        fr = self.stmts(body, fr)
        self.f.guards.pop()
        self.f.open = None
        return fr

    def test(self, s, kind, test, fr, arms, end=None):
        n = self.f.node(fr, kind, s.lineno, end or test.end_lineno)
        o = self.f.branch(kind, s.lineno, test.end_lineno, self.src(test), n, arms, self.eapi(test))
        self.expr(test, n)
        return n, o

    def stmt(self, s, fr):
        f = self.f
        if isinstance(s, (ast.Global, ast.Nonlocal)) or isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant):
            return fr  # docstrings and scope declarations run nothing
        if isinstance(s, ast.If):
            n, o = self.test(s, "if", s.test, fr, ["true", "false"])
            a = self.arm(o, "true", s.body, [(n, "true")])
            return a + self.arm(o, "false", s.orelse, [(n, "false")])
        if isinstance(s, (ast.While, ast.For, ast.AsyncFor)):
            if isinstance(s, ast.While):
                forever = isinstance(s.test, ast.Constant) and bool(s.test.value)
                n, o = self.test(s, "while", s.test, fr, ["true"] if forever else ["true", "false"])
                inn, out = "true", "false"
            else:
                forever = False
                n = f.node(fr, "for", s.lineno, s.iter.end_lineno)
                inn, out = "item", "exhausted"
                o = f.branch("for", s.lineno, s.iter.end_lineno, f"{self.src(s.target)} in {self.src(s.iter)}", n, [inn, out])
                self.expr(s.iter, n)
            sc = {"t": "loop", "break": [], "continue": []}
            f.scopes.append(sc)
            b = self.arm(o, inn, s.body, [(n, inn)])
            f.scopes.pop()
            f.connect(b + sc["continue"], n)
            after = [] if forever else self.arm(o, out, s.orelse, [(n, out)])
            return after + sc["break"]
        if isinstance(s, (ast.Try, getattr(ast, "TryStar", ast.Try))):
            return self.try_(s, fr)
        if isinstance(s, (ast.With, ast.AsyncWith)):
            n = f.block(fr, s.lineno, s.items[-1].context_expr.end_lineno)
            sup = None
            for i in s.items:
                self.expr(i.context_expr, n)
                if isinstance(i.context_expr, ast.Call) and ast.unparse(i.context_expr.func).endswith("suppress"):
                    sup = i.context_expr
            if sup is None:
                return self.stmts(s.body, [(n, "next")])
            d = f.node([(n, "exception")], "except", s.lineno)
            caught = ", ".join(map(ast.unparse, sup.args))
            o = f.branch("suppress", s.lineno, s.lineno, caught, d, ["suppressed", "unmatched"])
            f.scopes.append({"t": "except", "dispatch": d})
            out = self.arm(o, "body", s.body, [(n, "next")])
            f.scopes.pop()
            f.jump("raise", [(d, "unmatched")])
            return out + [(d, "suppressed")]
        if isinstance(s, ast.Match):
            n = f.node(fr, "match", s.lineno, s.subject.end_lineno)
            labels = ["case " + ast.unparse(c.pattern) + (f" if {ast.unparse(c.guard)}" if c.guard else "") for c in s.cases]
            o = f.branch("match", s.lineno, s.subject.end_lineno, self.src(s.subject), n, labels)
            self.expr(s.subject, n)
            out = []
            for c, l in zip(s.cases, labels):
                self.expr(c.guard, n)
                out += self.arm(o, l, c.body, [(n, l)])
            return out if labels[-1] == "case _" else out + [(n, "no match")]
        if isinstance(s, FN):
            n = f.block(fr, s.lineno, s.lineno)
            for d in s.decorator_list:
                self.expr(d, n)
            for d in s.args.defaults + [x for x in s.args.kw_defaults if x]:
                self.expr(d, n)
            self.fx.function(s, self.qual if f.d["kind"] != "module" else "", self.cls if f.d["kind"] == "module" else None,
                             [list(g) for g in f.guards], self)
            q = s.name if f.d["kind"] == "module" else f"{self.qual}.{s.name}"
            f.call(s.lineno, q, "defines", n)
            return [(n, "next")]
        if isinstance(s, ast.ClassDef):
            n = f.block(fr, s.lineno, s.lineno)
            for d in s.decorator_list + s.bases:
                self.expr(d, n)
            return self.fx.klass(s, "" if f.d["kind"] == "module" else self.qual, self, [(n, "next")])
        n = f.block(fr, s.lineno, s.end_lineno)
        nxt = [(n, "next")]
        if isinstance(s, ast.Return):
            self.expr(s.value, n)
            f.exit_(s.lineno, "return", self.src(s.value) if s.value else "", n)
            f.jump("return", [(n, "return")])
            f.open = None
            return []
        if isinstance(s, ast.Raise):
            self.expr(s.exc, n)
            self.expr(s.cause, n)
            f.exit_(s.lineno, "raise", self.src(s.exc) if s.exc else "(re-raise)", n)
            f.jump("raise", [(n, "raise")])
            f.open = None
            return []
        if isinstance(s, (ast.Break, ast.Continue)):
            k = "break" if isinstance(s, ast.Break) else "continue"
            f.jump(k, [(n, k)])
            f.open = None
            return []
        if isinstance(s, ast.Assert):
            f.open = None
            a = f.node(nxt, "assert", s.lineno, s.end_lineno)
            f.branch("assert", s.lineno, s.end_lineno, self.src(s.test), a, ["true", "false"], self.eapi(s.test))
            self.expr(s.test, a)
            f.jump("raise", [(a, "false")])
            return [(a, "true")]
        for c in ast.iter_child_nodes(s):
            if isinstance(c, ast.expr):
                self.expr(c, n)
        if isinstance(s, ast.Expr) and isinstance(s.value, ast.Call):
            t = ast.unparse(s.value.func)
            if t in ("sys.exit", "os._exit", "exit"):
                f.exit_(s.lineno, "exit", self.src(s.value), n)
                f.jump("raise" if t == "sys.exit" else "exit", [(n, "exit")])
                f.open = None
                return []
        return nxt

    def try_(self, s, fr):
        f = self.f
        fin = None
        if s.finalbody:
            fin = {"t": "finally", "in": [], "pending": []}
            f.scopes.append(fin)
        t = f.node(fr, "try", s.lineno)
        normal = []
        if s.handlers:
            d = f.node([(t, "exception")], "except", s.handlers[0].lineno)
            labels = ["except " + (ast.unparse(h.type) if h.type else "(all)") for h in s.handlers]
            catch_all = any(h.type is None or ast.unparse(h.type) == "BaseException" for h in s.handlers)
            o = f.branch("try", s.lineno, s.lineno, "exception raised in the try body", d,
                         ["no exception"] + labels + ([] if catch_all else ["unmatched"]))
            f.scopes.append({"t": "except", "dispatch": d})
            normal = self.arm(o, "body", s.body, [(t, "next")])
            f.scopes.pop()
            normal = self.arm(o, "no exception", s.orelse, normal) if s.orelse else normal
            for h, l in zip(s.handlers, labels):
                normal += self.arm(o, l, h.body, [(d, l)])
            if not catch_all:
                f.jump("raise", [(d, "unmatched")])
        else:
            f.branch("try-finally", s.lineno, s.lineno, "exception raised in the try body", t, ["no exception", "exception"])
            f.jump("raise", [(t, "exception")])
            f.open = None
            normal = self.stmts(s.body, [(t, "next")])
        if fin is None:
            return normal
        f.scopes.pop()
        n = f.node(normal + fin["in"], "finally", s.finalbody[0].lineno)
        out = self.stmts(s.finalbody, [(n, "next")])
        f.open = None
        for kind, level in fin["pending"]:
            f.jump(kind, [(a, f"{kind} after finally" if l == "next" else f"{l}; {kind} after finally") for a, l in out], level)
        return out if normal else []


def squash_call(e):
    t = " ".join(ast.unparse(e).split())
    return t if len(t) < 120 else t[:117] + "..."


class FileX:
    def __init__(self, path, text):
        self.path, self.text, self.lines = path, text, text.split("\n")
        self.raw_lines = text.encode().split(b"\n")
        p = path[4:] if path.startswith("lib/") else path
        self.is_pkg = p.endswith("/__init__.py")
        self.module = p.removesuffix(".py").removesuffix("/__init__").replace("/", ".")
        self.out, self.classes = [], {}
        tree = ast.parse(text)
        self.imports = import_map(self.own(tree, True), self.module, self.is_pkg)
        self.assigns = {t.id: ast.unparse(n.value) for n in tree.body if isinstance(n, ast.Assign)
                        for t in n.targets if isinstance(t, ast.Name)
                        and isinstance(n.value, (ast.Name, ast.Attribute))}
        self.names = {}
        FB(self, tree, "<module>", "module", tree.body)

    def own(self, node, everything=False):
        """Nodes of a function without those of nested functions."""
        todo = list(ast.iter_child_nodes(node))
        while todo:
            n = todo.pop()
            yield n
            if not isinstance(n, FN + (ast.ClassDef, ast.Lambda)):
                todo += ast.iter_child_nodes(n)

    def qual(self, q):
        """A second definition of the same name gets a ~N suffix."""
        self.names[q] = self.names.get(q, 0) + 1
        return q if self.names[q] == 1 else f"{q}~{self.names[q]}"

    def function(self, s, outer, cls, guards, parent):
        q = self.qual(f"{outer}.{s.name}" if outer else s.name)
        a = s.args
        ps = [x.arg for x in a.posonlyargs + a.args] + (["*" + a.vararg.arg] if a.vararg else []) + \
             [x.arg for x in a.kwonlyargs] + (["**" + a.kwarg.arg] if a.kwarg else [])
        FB(self, s, q, "async" if isinstance(s, ast.AsyncFunctionDef) else "def", s.body, cls or parent.cls,
           dict(params=ps, doc=ast.get_docstring(s), decorators=[ast.unparse(d) for d in s.decorator_list],
                def_guards=guards, parent=parent.qual, own_cls=cls))
        return q

    def klass(self, s, outer, parent, fr):
        q = self.qual(f"{outer}.{s.name}" if outer else s.name)
        attrs = {}
        for n in ast.walk(s):
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call):
                for t in n.targets:
                    if isinstance(t, ast.Attribute) and ast.unparse(t.value) == "self":
                        attrs.setdefault(t.attr, set()).add(ast.unparse(n.value.func))
        self.classes[q] = dict(bases=[ast.unparse(b) for b in s.bases], line=s.lineno, end=s.end_lineno,
                               doc=ast.get_docstring(s), methods={},
                               attr_types={k: next(iter(v)) for k, v in attrs.items() if len(v) == 1})
        for b in s.body:
            if isinstance(b, FN):
                n = parent.f.block(fr, b.lineno, b.lineno)
                for d in b.decorator_list + b.args.defaults + [x for x in b.args.kw_defaults if x]:
                    parent.expr(d, n)
                m = self.function(b, q, q, [list(g) for g in parent.f.guards], parent)
                self.classes[q]["methods"][b.name] = m
                parent.f.call(b.lineno, m, "defines", n)
                fr = [(n, "next")]
            elif isinstance(b, ast.ClassDef):
                fr = self.klass(b, q, parent, fr)
            else:
                fr = parent.stmt(b, fr)
        return fr


def extract(path, text):
    fx = FileX(path, text)
    comments = [(t.start[0], t.string) for t in tokenize.generate_tokens(io.StringIO(text).readline)
                if t.type == tokenize.COMMENT]
    return dict(path=path, lang="python", module=fx.module, is_pkg=fx.is_pkg, imports=fx.imports,
                assigns=fx.assigns, classes=fx.classes, funcs=fx.out, comments=comments)
