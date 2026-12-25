"""The merge bed plus what group 25 needs: an eclass directory (Portage's search skips a
repository without one), stdin for --ask, and a shorter report."""
import atexit, json, os, shlex, subprocess, sys
sys.path.insert(0, "scenarios")
import merge
from merge import merge_case
_init = merge.Side.__init__
def _side(self, *a):
    _init(self, *a)
    merge._write(self.repo + "/eclass/x.eclass", ":")
merge.Side.__init__ = _side
INPUT = {"text": ""}
_run = subprocess.run
def _r(*a, **k):
    if not INPUT["text"]:
        return _run(*a, **k)
    master, slave = os.openpty()          # --ask wants a terminal on stdin
    os.write(master, INPUT["text"].encode() + b"\x04")
    try:
        return _run(*a, stdin=slave, **{**k, "timeout": 60})
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(a, "timeout", "", "")
    finally:
        os.close(master); os.close(slave)
merge.subprocess.run = _r
def answer(text):
    def set_stdin(root):
        INPUT["text"] = text
    set_stdin.__name__ = "stdin=" + repr(text)
    return set_stdin

def record():
    """For the cases that drive each side by hand: keep Portuale's commands for run.py."""
    runs, side_run = [], merge.Side.run

    def recorded(self, argv):
        rc, out = side_run(self, argv)
        if self.who == "portuale":
            print(f"[run {len(runs)}] {shlex.join(argv)}")
            runs.append({"argv": argv, "portuale": {"rc": rc, "out": out}})
        return rc, out

    def save():
        if runs and os.environ.get("CMP_JSON"):
            with open(os.environ["CMP_JSON"], "w") as f:
                json.dump(runs, f)

    merge.Side.run = recorded
    atexit.register(save)
