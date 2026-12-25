import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g28_lib import *
def look(root):
    p = root + "/var/lib/portage/config"
    print("  ", "portage " if "merge-portage-" in root else "portuale", "config:", repr(open(p).read()[:200]) if os.path.exists(p) else "(absent)")
E = {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\nsrc_install() { insinto /etc; echo a > a; doins a; }'}}
merge_case("emaint cleanconfmem after an install", [["=dev-libs/a-1", C], look, ["BIN", "emaint", "--check", "cleanconfmem"],
           ["BIN", "emaint", "--check", "all"]], E)
merge_case("control: no config file", [["=dev-libs/a-1", C], writes({"/var/lib/portage/config": None}), ["BIN", "emaint", "--check", "cleanconfmem"]], E)
merge_case("empty config file left by Portage", [writes({"/var/lib/portage/config": ""}), ["BIN", "emaint", "--check", "cleanconfmem"]], E)
for m in ("movebin", "moveinst", "revisions", "vdb"):
    merge_case("emaint module " + m, [["BIN", "emaint", "--check", m]], E)
