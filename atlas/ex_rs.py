"""Rust front end (tree-sitter).

Forks: if / if let, match, while, for, loop, let-else, `?`, assert!, and `&&` / `||` (recorded, not drawn).
`#[cfg(test)]` items are left out. Macro bodies are token trees: forks written inside one are not seen.
"""
import re

import tree_sitter_rust
from tree_sitter import Language, Parser

from .cfg import RAISE, Func

LANG = Language(tree_sitter_rust.language())
PANICS = {"panic", "unreachable", "todo", "unimplemented", "bail"}
ASSERTS = {"assert", "assert_eq", "assert_ne", "debug_assert", "debug_assert_eq", "debug_assert_ne"}
CLOSURES = ("closure_expression", "async_block")


def text(n):
    return n.text.decode(errors="replace")


def line(n):
    return n.start_point[0] + 1


def end(n):
    return n.end_point[0] + 1


def attributes(n):
    a, p = [], n.prev_named_sibling
    while p is not None and p.type in ("attribute_item", "line_comment", "block_comment"):
        if p.type == "attribute_item":
            a.append(text(p))
        p = p.prev_named_sibling
    return a[::-1]


def docstring(n):
    d, p = [], n.prev_named_sibling
    while p is not None and p.type in ("attribute_item", "line_comment", "block_comment"):
        if text(p).startswith(("///", "/**")):
            d.append(text(p)[3:].rstrip("/*\n "))
        p = p.prev_named_sibling
    return "\n".join(x.strip() for x in d[::-1]) or None


class FB:
    """Builds one function or closure."""

    def __init__(self, fx, node, qual, kind, body, impl=None, extra=None):
        self.fx, self.qual, self.impl, self.loops = fx, qual, impl, []
        self.f = f = Func(fx.path, qual, kind, line(node), end(node), text(node), lang="rust", cls=impl, **(extra or {}))
        fr = self.walk(body, [(0, "next")])
        if fr and body.type == "block":
            tail = body.named_children[-1] if body.named_children else None
            if tail is not None and tail.type not in ("expression_statement", "let_declaration"):
                n = self.here(fr, tail)
                f.exit_(line(tail), "return", text(tail), n)
                fr = [(n, "return")]
        fx.funcs.append(f.done(fr))

    def here(self, fr, n):
        """The node in which straight-line code at this point runs."""
        if len(fr) == 1 and fr[0][1] == "next" and self.f.nodes[fr[0][0]]["kind"] != "entry":
            i = fr[0][0]
            self.f.nodes[i]["end"] = max(self.f.nodes[i]["end"], line(n))
            return i
        return self.f.node(fr, "block", line(n))

    def arm(self, o, arm, node, fr):
        self.f.guards.append((o, arm))
        self.f.open = None
        fr = self.walk(node, fr) if node is not None else fr
        self.f.guards.pop()
        self.f.open = None
        return fr

    def walk(self, n, fr):
        """Add what evaluating `n` does after the frontier `fr`; return the new frontier."""
        if not fr:
            return fr
        h = getattr(self, "w_" + n.type, None)
        if h:
            return h(n, fr)
        for c in n.named_children:
            fr = self.walk(c, fr)
        return fr

    # items inside a body are their own functions
    def w_function_item(self, n, fr):
        self.fx.function(n, self.qual, None)
        return fr

    def w_attribute_item(self, n, fr):
        return fr

    w_line_comment = w_block_comment = w_impl_item = w_struct_item = w_use_declaration = w_attribute_item

    def w_closure_expression(self, n, fr):
        q = f"{self.qual}.<{'closure' if n.type == 'closure_expression' else 'async'}:{line(n)}:{n.start_point[1]}>"
        i = self.here(fr, n)
        self.f.call(line(n), q, "defines", i)
        body = n.child_by_field_name("body") if n.type == "closure_expression" else n.named_children[-1]
        FB(self.fx, n, q, "closure", body, self.impl)
        return [(i, "next")]

    w_async_block = w_closure_expression

    def w_if_expression(self, n, fr):
        cond = n.child_by_field_name("condition")
        i = self.f.node(self.walk(cond, fr), "if", line(n))
        o = self.f.branch("if", line(n), end(cond), text(cond), i, ["true", "false"])
        out = self.arm(o, "true", n.child_by_field_name("consequence"), [(i, "true")])
        return out + self.arm(o, "false", n.child_by_field_name("alternative"), [(i, "false")])

    def w_match_expression(self, n, fr):
        value = n.child_by_field_name("value")
        i = self.f.node(self.walk(value, fr), "match", line(n))
        arms = [c for c in n.child_by_field_name("body").named_children if c.type == "match_arm"]
        labels = [" ".join(text(a.child_by_field_name("pattern")).split())[:120] for a in arms]
        o = self.f.branch("match", line(n), end(value), text(value), i, labels)
        out = []
        for a, label in zip(arms, labels):
            guard = a.child_by_field_name("pattern").child_by_field_name("condition")
            start = [(i, label)]
            if guard is not None:
                self.f.guards.append((o, label))
                start = self.walk(guard, start)
                self.f.guards.pop()
            out += self.arm(o, label, a.child_by_field_name("value"), start)
        return out

    def loop(self, n, fr, kind, cond, arms, forever=False):
        i = self.f.node(fr, kind, line(n))
        o = self.f.branch(kind, line(n), line(n) if cond is None else end(cond),
                          "loop" if cond is None else text(cond), i, arms)
        label = next((text(c) for c in n.named_children if c.type == "label"), None)
        sc = {"t": "loop", "break": [], "continue": []}
        self.f.scopes.append(sc)
        self.loops.append(label)
        body = self.arm(o, arms[0], n.child_by_field_name("body"), [(i, arms[0])])
        self.loops.pop()
        self.f.scopes.pop()
        self.f.connect(body + sc["continue"], i)
        return ([] if forever else [(i, arms[1])]) + sc["break"]

    def w_while_expression(self, n, fr):
        cond = n.child_by_field_name("condition")
        return self.loop(n, self.walk(cond, fr), "while", cond, ["true", "false"])

    def w_loop_expression(self, n, fr):
        return self.loop(n, fr, "loop", None, ["true"], forever=True)

    def w_for_expression(self, n, fr):
        value = n.child_by_field_name("value")
        return self.loop(n, self.walk(value, fr), "for", value, ["item", "exhausted"])

    def jump(self, n, fr, kind):
        i = self.here(fr, n)
        label = next((text(c) for c in n.named_children if c.type == "label"), None)
        level = self.loops[::-1].index(label) + 1 if label in self.loops and label else 1
        self.f.jump(kind, [(i, kind)], level)
        return []

    def w_break_expression(self, n, fr):
        for c in n.named_children:
            if c.type != "label":
                fr = self.walk(c, fr)
        return self.jump(n, fr, "break") if fr else fr

    def w_continue_expression(self, n, fr):
        return self.jump(n, fr, "continue")

    def w_return_expression(self, n, fr):
        for c in n.named_children:
            fr = self.walk(c, fr)
        if not fr:
            return fr
        i = self.here(fr, n)
        self.f.exit_(line(n), "return", text(n.named_children[0]) if n.named_children else "", i)
        self.f.jump("return", [(i, "return")])
        return []

    def w_try_expression(self, n, fr):
        inner = n.named_children[0]
        fr = self.walk(inner, fr)
        if not fr:
            return fr
        i = self.f.node(fr, "?", end(n))
        self.f.branch("?", end(n), end(n), text(inner), i, ["ok", "err"])
        self.f.exit_(end(n), "?", text(inner), i)
        self.f.jump("return", [(i, "err")])
        return [(i, "ok")]

    def w_let_declaration(self, n, fr):
        value, other = n.child_by_field_name("value"), n.child_by_field_name("alternative")
        if value is not None:
            fr = self.walk(value, fr)
        if other is None or not fr:
            return [(self.here(fr, n), "next")] if fr else fr
        i = self.f.node(fr, "let-else", line(n))
        o = self.f.branch("let-else", line(n), end(value), f"let {text(n.child_by_field_name('pattern'))} = {text(value)}",
                          i, ["match", "else"])
        self.arm(o, "else", other, [(i, "else")])
        return [(i, "match")]

    def w_binary_expression(self, n, fr):
        op = n.child_by_field_name("operator")
        if op is not None and text(op) in ("&&", "||") and (n.parent is None or text(n.parent.child_by_field_name("operator") or n) != text(op)):
            self.f.branch("bool-and" if text(op) == "&&" else "bool-or", line(n), end(n), text(n), None,
                          [text(c)[:160] for c in n.named_children])
        for c in n.named_children:
            fr = self.walk(c, fr)
        return fr

    def w_call_expression(self, n, fr):
        fn, args = n.child_by_field_name("function"), n.child_by_field_name("arguments")
        fr = self.walk(fn, fr)
        fr = self.walk(args, fr)
        if not fr:
            return fr
        i = self.here(fr, n)
        if fn.type == "generic_function":
            fn = fn.child_by_field_name("function")
        if fn.type == "field_expression":
            v = fn.child_by_field_name("value")
            name = ("self." if text(v) == "self" else "?.") + text(fn.child_by_field_name("field"))
        else:
            name = "".join(text(fn).split())
        self.f.call(line(n), name, "call", i)
        return [(i, "next")]

    def w_macro_invocation(self, n, fr):
        name = text(n.child_by_field_name("macro")).split("::")[-1]
        i = self.here(fr, n)
        if name in PANICS:
            self.f.exit_(line(n), "panic", text(n), i)
            self.f.connect([(i, "panic")], RAISE)
            return []
        if name in ASSERTS:
            self.f.branch("assert", line(n), end(n), text(n), i, ["true", "false"])
            self.f.connect([(i, "false")], RAISE)
        return [(i, "next")]


class FX:
    """Everything found in one file."""

    def __init__(self, path, src):
        self.path, self.funcs, self.comments, self.uses, self.errors = path, [], [], {}, []
        tree = Parser(LANG).parse(src)
        self.items(tree.root_node, "", None)
        self.scan(tree.root_node)
        top = Func(path, "<module>", "module", 1, end(tree.root_node), src, lang="rust")
        self.funcs.append(top.done([(0, "next")]))

    def scan(self, root):
        todo = [root]
        while todo:
            n = todo.pop()
            if n.type in ("line_comment", "block_comment"):
                self.comments.append((line(n), text(n).rstrip("\n")))
            elif n.type == "ERROR":
                self.errors.append(line(n))
            todo += n.children

    def items(self, parent, prefix, impl):
        for n in parent.named_children:
            if any(re.search(r"cfg\((all\()?\s*test\b|^#\[test\]", a) for a in attributes(n)):
                continue
            if n.type == "function_item":
                self.function(n, prefix, impl)
            elif n.type in ("impl_item", "trait_item"):
                t = n.child_by_field_name("type" if n.type == "impl_item" else "name")
                name = re.sub(r"<.*", "", text(t)).strip("& ")
                body = n.child_by_field_name("body")
                if body is not None:
                    self.items(body, f"{prefix}.{name}" if prefix else name, f"{prefix}.{name}" if prefix else name)
            elif n.type == "mod_item" and n.child_by_field_name("body") is not None:
                name = text(n.child_by_field_name("name"))
                self.items(n.child_by_field_name("body"), f"{prefix}.{name}" if prefix else name, None)
            elif n.type == "use_declaration":
                for m in re.finditer(r"((?:\w+::)+)(\w+)(?:\s+as\s+(\w+))?", text(n)):
                    self.uses[m[3] or m[2]] = m[1] + m[2]

    def function(self, n, prefix, impl):
        body = n.child_by_field_name("body")
        if body is None:
            return
        name = text(n.child_by_field_name("name"))
        params = n.child_by_field_name("parameters")
        attrs = attributes(n)
        FB(self, n, f"{prefix}.{name}" if prefix else name, "method" if impl else "function", body, impl,
           dict(params=[" ".join(text(p).split()) for p in params.named_children], doc=docstring(n),
                decorators=attrs, def_guards=[a for a in attrs if a.startswith("#[cfg(")]))


def extract(path, src):
    fx = FX(path, src)
    return dict(path=path, lang="rust", funcs=fx.funcs, comments=fx.comments, uses=fx.uses, errors=fx.errors)
