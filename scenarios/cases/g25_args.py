import sys; sys.path.insert(0, "scenarios/cases"); from g25_lib import *; record()
s = [merge.Side(w, {"dev-libs/a-1": {}, "dev-libs/a-2": {}, "dev-libs/b-1": {}}, "", {}) for w in ("portage", "portuale")]
forms = ["-pv", "-p -j4", "-p -j 4", "-p --jobs 4", "-p -l 2.5", "-p -l", "-p -D2", "-p --deep 2", "-p -j", "-pj2v", "-puDN", "-p --ask n", "-p -a n", "-p --with-bdeps y",
         "-p --color n", "--pret", "--prete --verb", "-p --unins", "-p --onesh", "-p -k n", "-p -g n", "-p --binpkg-respect-use y", "-p --root-deps", "-p --root-deps rdeps",
         "-p --select n", "-p --backtrack 3", "-p --backtrack=x", "-p -j x", "-p --jobs=-1", "-p -X dev-libs/b", "-p -Xdev-libs/b", "-p --exclude=dev-libs/b", "-p -n", "-p -NU",
         "-p --quickpkg-direct y", "-p --load-average=abc", "-p --bogus", "-p -Z", "-p --verbose-conflicts", "-p --complete-graph-if-new-use y",
         "-p --fail-clean y", "-p --nospinner", "-p -F", "-p --columns", "-pe", "-p --tree --unordered-display", "-p --keep-going y", "-p -q y", "-p --depclean -W dev-libs/a", "-p -C --depclean", "--check-news --pretend"]
for f in forms:
    res = [x.run(["emerge", *f.split(), "dev-libs/a"]) for x in s]
    def plan(o): return [l for l in o.splitlines() if l.startswith("[")]
    a, b = res
    if a[0] != b[0] or plan(a[1]) != plan(b[1]):
        print("##", f, "\n portage", a[0], a[1].strip().splitlines()[-3:], "\n portuale", b[0], b[1].strip().splitlines()[-3:])
