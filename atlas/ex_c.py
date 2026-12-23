"""C front end (tree-sitter). Only the small extension modules in src/."""
import re

import tree_sitter_c
from tree_sitter import Language, Parser

from .cfg import Func

PARSER = Parser(Language(tree_sitter_c.language()))


class CB:
    def __init__(self, fx, node, name):
        self.fx = fx
        a, b = node.start_point[0] + 1, node.end_point[0] + 1
        self.f = f = Func(fx.path, name, "function", a, b, node.text, lang="c")
        self.labels, self.gotos = {}, []
        fr = self.run(node.child_by_field_name("body"), [(0, "next")])
        for src, label in self.gotos:
            f.connect([(src, "goto " + label)], self.labels.get(label, 1))
        fx.out.append(f.done(fr))

    def t(self, n):
        return n.text.decode(errors="replace") if n else ""

    def expr(self, e, node):
        if e is None:
            return
        ln = e.start_point[0] + 1
        if e.type == "call_expression":
            self.f.call(ln, self.t(e.child_by_field_name("function")), "call", node)
        elif e.type == "binary_expression" and self.t(e.child_by_field_name("operator")) in ("&&", "||"):
            op = self.t(e.child_by_field_name("operator"))
            self.f.branch("bool-and" if op == "&&" else "bool-or", ln, e.end_point[0] + 1, self.t(e), node,
                          [self.t(e.child_by_field_name(k))[:160] for k in ("left", "right")])
        elif e.type == "conditional_expression":
            self.f.branch("ternary", ln, e.end_point[0] + 1, self.t(e.child_by_field_name("condition")), node, ["true", "false"])
        for c in e.named_children:
            self.expr(c, node)

    def arm(self, o, arm, s, fr):
        self.f.guards.append((o, arm))
        self.f.open = None
        fr = self.run(s, fr) if s else fr
        self.f.guards.pop()
        self.f.open = None
        return fr

    def many(self, nodes, fr):
        for n in nodes:
            fr = self.run(n, fr)
        return fr

    def run(self, s, fr):
        f, ty = self.f, s.type
        ln, end = s.start_point[0] + 1, s.end_point[0] + 1
        F = s.child_by_field_name
        if ty == "comment":
            return fr
        if ty in ("compound_statement", "else_clause") or ty.startswith("preproc_"):
            return self.many([c for c in s.named_children if not c.type.startswith(("identifier", "preproc_arg"))], fr)
        if ty == "if_statement":
            n = f.node(fr, "if", ln)
            o = f.branch("if", ln, F("condition").end_point[0] + 1, self.t(F("condition")), n, ["true", "false"])
            self.expr(F("condition"), n)
            return self.arm(o, "true", F("consequence"), [(n, "true")]) + self.arm(o, "false", F("alternative"), [(n, "false")])
        if ty in ("while_statement", "for_statement", "do_statement"):
            kind = ty.split("_")[0]
            if kind == "for" and F("initializer"):
                fr = self.run(F("initializer"), fr)
            c = F("condition")
            text = self.t(c) or "1"
            forever = text.strip("()") in ("1", "true")
            n = f.node(fr, kind, ln)
            o = f.branch(kind, ln, ln, text, n, ["true"] if forever else ["true", "false"])
            self.expr(c, n)
            self.expr(F("update"), n)
            sc = {"t": "loop", "break": [], "continue": []}
            f.scopes.append(sc)
            fr = self.arm(o, "true", F("body"), [(n, "true")])
            f.scopes.pop()
            f.connect(fr + sc["continue"], n)
            return ([] if forever else [(n, "false")]) + sc["break"]
        if ty == "switch_statement":
            n = f.node(fr, "switch", ln)
            cases = [c for c in F("body").named_children if c.type == "case_statement"]
            labels = ["case " + self.t(c.child_by_field_name("value")) if c.child_by_field_name("value") else "default" for c in cases]
            o = f.branch("switch", ln, ln, self.t(F("condition")), n, labels)
            self.expr(F("condition"), n)
            sc = {"t": "switch", "break": []}
            f.scopes.append(sc)
            fall = []
            for c, l in zip(cases, labels):
                v = c.child_by_field_name("value")
                f.guards.append((o, l))
                fall = self.many([x for x in c.named_children if v is None or x.id != v.id], fall + [(n, l)])
                f.guards.pop()
                f.open = None
            f.scopes.pop()
            return fall + sc["break"] + ([] if "default" in labels else [(n, "no match")])
        if ty == "labeled_statement":
            n = f.node(fr, "label", ln)
            self.labels[self.t(F("label"))] = n
            return self.many(s.named_children[1:], [(n, "next")])
        n = f.block(fr, ln, end)
        self.expr(s, n)
        if ty == "goto_statement":
            self.gotos.append((n, self.t(F("label"))))
        elif ty == "return_statement":
            f.exit_(ln, "return", self.t(s)[6:].strip(" ;"), n)
            f.jump("return", [(n, "return")])
        elif ty in ("break_statement", "continue_statement"):
            k = ty.split("_")[0]
            f.jump(k, [(n, k)])
        else:
            return [(n, "next")]
        f.open = None
        return []


class FileX:
    def __init__(self, path, raw):
        self.path, self.out, self.comments = path, [], []
        # UNUSED is an attribute macro the grammar cannot know; blank it in place.
        tree = PARSER.parse(re.sub(rb"\bUNUSED\b", b"      ", raw))
        self.errors = []
        todo = [tree.root_node]
        while todo:
            n = todo.pop()
            if n.type == "comment":
                self.comments.append((n.start_point[0] + 1, n.text.decode(errors="replace")))
            if n.type == "ERROR" or n.is_missing:
                self.errors.append(n.start_point[0] + 1)
            if n.type == "function_definition":
                d = n.child_by_field_name("declarator")
                while d.type != "identifier" and d.child_by_field_name("declarator"):
                    d = d.child_by_field_name("declarator")
                CB(self, n, d.text.decode())
            todo += n.children


def extract(path, raw):
    fx = FileX(path, raw)
    return dict(path=path, lang="c", funcs=fx.out, comments=sorted(fx.comments), errors=fx.errors)
