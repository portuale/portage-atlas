"""Control-flow graph builder shared by the Python, shell and C front ends.

A *frontier* is a list of dangling edges ``(node, label)`` waiting for the next
node. Jumps (return, raise, break, continue, exit) walk the scope stack.
``finally`` bodies are built once and shared by every way of reaching them, so
the graph can contain a path that enters by one route and leaves by another.
"""
import hashlib

ENTRY, EXIT, RAISE = 0, 1, 2


def sha(text):
    if isinstance(text, str):
        text = text.encode()
    return hashlib.sha1(text).hexdigest()[:12]


def squash(text, limit=600):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


class Func:
    """One function (or the top level of a file) and everything found in it."""

    def __init__(self, path, qual, kind, line, end, src, **extra):
        self.d = dict(path=path, qual=qual, kind=kind, line=line, end=end,
                      sha=sha(src), **extra)
        self.nodes = [dict(kind="entry", line=line), dict(kind="exit", line=end),
                      dict(kind="raise", line=end)]
        self.edges, self.branches, self.calls, self.exits = [], [], [], []
        self.guards, self.scopes = [], []
        self.open = None

    # --- nodes -----------------------------------------------------------
    def connect(self, fr, node):
        for src, label in fr:
            e = (src, node, label)
            if e not in self._seen:
                self._seen.add(e)
                self.edges.append(e)

    @property
    def _seen(self):
        return self.__dict__.setdefault("_s", set())

    def node(self, fr, kind, line, end=None):
        self.nodes.append(dict(kind=kind, line=line, end=end or line))
        n = len(self.nodes) - 1
        self.connect(fr, n)
        self.open = None
        return n

    def block(self, fr, line, end):
        """Put a simple statement in the open basic block, or start one."""
        if self.open is not None and fr == [(self.open, "next")]:
            self.nodes[self.open]["end"] = max(self.nodes[self.open]["end"], end)
            return self.open
        n = self.node(fr, "block", line, end)
        self.open = n
        return n

    def branch(self, kind, line, end, cond, node=None, arms=(), eapi=None, full=None):
        b = dict(ord=len(self.branches), kind=kind, line=line, end=end,
                 cond=squash(cond), node=node, arms=list(arms),
                 guards=[list(g) for g in self.guards], eapi=eapi,
                 full=squash(full) if full else None)
        self.branches.append(b)
        return b["ord"]

    def call(self, line, target, kind="call", node=None, **extra):
        self.calls.append(dict(line=line, target=target, kind=kind, node=node,
                               guard=list(self.guards[-1]) if self.guards else None, **extra))

    def exit_(self, line, kind, text, node):
        self.exits.append(dict(line=line, kind=kind, text=squash(text, 240), node=node,
                               guard=list(self.guards[-1]) if self.guards else None))

    # --- jumps -----------------------------------------------------------
    def jump(self, kind, fr, level=1):
        if not fr:
            return
        for sc in reversed(self.scopes):
            t = sc["t"]
            if t == "finally":
                sc["in"] += [(n, f"{l}" if l != "next" else kind) for n, l in fr]
                if (kind, level) not in sc["pending"]:
                    sc["pending"].append((kind, level))
                return
            if t == "except" and kind == "raise":
                self.connect(fr, sc["dispatch"])
                return
            if t == "loop" and kind in ("break", "continue"):
                if level > 1:
                    level -= 1
                    continue
                sc[kind] += fr
                return
            if t == "switch" and kind == "break":
                sc["break"] += fr
                return
            if t == "subshell" and kind in ("exit", "return", "break", "continue"):
                sc["out"] += fr
                return
        self.connect(fr, RAISE if kind in ("raise", "die") else EXIT)

    def done(self, fr):
        self.connect(fr, EXIT)
        self.__dict__.pop("_s", None)
        reach, todo = {0}, [0]
        nxt = {}
        for a, b, _ in self.edges:
            nxt.setdefault(a, []).append(b)
        while todo:
            for b in nxt.get(todo.pop(), ()):
                if b not in reach:
                    reach.add(b)
                    todo.append(b)
        self.d["unreachable"] = [i for i in range(3, len(self.nodes)) if i not in reach]
        return dict(func=self.d, nodes=self.nodes, edges=self.edges,
                    branches=self.branches, calls=self.calls, exits=self.exits)


# --- EAPI three-valued logic: {eapi: True/False/None} --------------------
def t_not(a):
    return a and {k: (None if v is None else not v) for k, v in a.items()}


def t_and(parts, is_and=True):
    """AND/OR of maps; a part that does not depend on the EAPI is None."""
    if not any(parts):
        return None
    keys = next(p for p in parts if p)
    out = {}
    stop = not is_and
    for k in keys:
        vals = [p[k] if p else None for p in parts]
        out[k] = stop if stop in vals else (None if None in vals else is_and)
    return out
