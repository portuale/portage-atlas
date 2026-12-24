import os, sys
sys.path.insert(0, "scenarios"); from merge import *
def m(*a): return ["-1", "--nodeps", *a, "--color=n"]
def U(*a): return ["--unmerge", *a, "--color=n"]
def pkg(body): return {"BODY": 'S="${WORKDIR}"\nsrc_install() {\n' + body + "\n}"}
def conf(path, text): return f'mkdir -p "${{D}}$(dirname {path})"; echo "{text}" > "${{D}}{path}"'
def V(*texts, path="/etc/a.conf"): return {f"dev-libs/a-{i+1}": pkg(conf(path, t)) for i, t in enumerate(texts)}
def put(path, text):
    def f(r):
        p = r + path; os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as h: h.write(text + "\n")
    f.__name__ = f"write {path}={text}"; return f
def rm(path):
    def f(r): os.remove(r + path)
    f.__name__ = f"rm {path}"; return f
def ln(path, target):
    def f(r):
        p = r + path; os.makedirs(os.path.dirname(p), exist_ok=True)
        if os.path.lexists(p): os.remove(p)
        os.symlink(target, p)
    f.__name__ = f"ln {path}->{target}"; return f
P = 'CONFIG_PROTECT="/etc"\n'
w = sys.argv[1]
if w == "repeat":
    E = V("one", "two", "three", "two", "mine")
    merge_case("repeat", [m("=dev-libs/a-1"), put("/etc/a.conf", "mine"), m("=dev-libs/a-2"), m("=dev-libs/a-3"),
        m("=dev-libs/a-3"), m("=dev-libs/a-4"), m("=dev-libs/a-4"), m("--noconfmem", "=dev-libs/a-4"), m("=dev-libs/a-5")], E, P)
if w == "gaps":
    E = V("one", "two")
    merge_case("gaps", [m("=dev-libs/a-1"), put("/etc/a.conf", "mine"), put("/etc/._cfg0005_a.conf", "x"), put("/etc/._cfg0002_a.conf", "two"),
        put("/etc/._cfg9_a.conf", "y"), put("/etc/._cfg0007_other", "z"), m("=dev-libs/a-2")], E, P)
    merge_case("latest-same", [m("=dev-libs/a-1"), put("/etc/a.conf", "mine"), put("/etc/._cfg0005_a.conf", "two"), m("=dev-libs/a-2")], E, P)
if w == "deleted":
    E = V("one", "two")
    merge_case("user-deleted", [m("=dev-libs/a-1"), rm("/etc/a.conf"), m("=dev-libs/a-2")], E, P)
    merge_case("unmodified", [m("=dev-libs/a-1"), m("=dev-libs/a-2")], E, P)
    merge_case("unmerge-reinstall", [m("=dev-libs/a-1"), put("/etc/a.conf", "mine"), m("=dev-libs/a-2"), U("dev-libs/a"), m("=dev-libs/a-2")], E, P)
    merge_case("revert-to-installed", [m("=dev-libs/a-1"), put("/etc/a.conf", "mine"), m("=dev-libs/a-2"), rm("/etc/._cfg0000_a.conf"), put("/etc/a.conf", "one"), m("=dev-libs/a-2")], E, P)
if w == "mask":
    E = {"dev-libs/a-1": pkg(conf("/etc/a.conf", "one") + "\n" + conf("/etc/env.d/a", "one") + "\n" + conf("/etc/m/keep/a", "one") + "\n" + conf("/etc/m/a", "one") + "\n" + conf("/etcx/a", "one") + "\n" + conf("/opt/one.cfg", "one")),
         "dev-libs/a-2": pkg(conf("/etc/a.conf", "two") + "\n" + conf("/etc/env.d/a", "two") + "\n" + conf("/etc/m/keep/a", "two") + "\n" + conf("/etc/m/a", "two") + "\n" + conf("/etcx/a", "two") + "\n" + conf("/opt/one.cfg", "two"))}
    edits = [put(p, "mine") for p in ("/etc/a.conf", "/etc/env.d/a", "/etc/m/keep/a", "/etc/m/a", "/etcx/a", "/opt/one.cfg")]
    merge_case("mask", [m("=dev-libs/a-1"), *edits, m("=dev-libs/a-2")], E, 'CONFIG_PROTECT="/etc /opt/one.cfg"\nCONFIG_PROTECT_MASK="/etc/m"\n')
    merge_case("nested", [m("=dev-libs/a-1"), *edits, m("=dev-libs/a-2")], E, 'CONFIG_PROTECT="/etc/ /etc/m/keep /opt/one.cfg/"\nCONFIG_PROTECT_MASK="/etc/m/ /etc/a.conf"\n')
if w == "types":
    E = V("one", "two")
    merge_case("live-symlink", [m("=dev-libs/a-1"), put("/etc/real", "mine"), ln("/etc/a.conf", "real"), m("=dev-libs/a-2")], E, P, show=("/etc/a.conf", "/etc/real"))
    merge_case("dangling", [m("=dev-libs/a-1"), ln("/etc/a.conf", "nowhere"), m("=dev-libs/a-2")], E, P, show=("/etc/a.conf",))
    def mkdir(r):
        os.remove(r + "/etc/a.conf"); os.mkdir(r + "/etc/a.conf")
    merge_case("live-dir", [m("=dev-libs/a-1"), mkdir, m("=dev-libs/a-2")], E, P, show=("/etc/a.conf",))
    S = {"dev-libs/a-1": pkg("mkdir -p \"${D}/etc\"; echo one > \"${D}/etc/t\"; dosym t /etc/l"),
         "dev-libs/a-2": pkg("mkdir -p \"${D}/etc\"; echo two > \"${D}/etc/u\"; dosym u /etc/l; echo one > \"${D}/etc/t\""),
         "dev-libs/a-3": pkg("mkdir -p \"${D}/etc\"; echo two > \"${D}/etc/l\"")}
    merge_case("sym-update", [m("=dev-libs/a-1"), m("=dev-libs/a-2")], S, P)
    merge_case("sym-user", [m("=dev-libs/a-1"), ln("/etc/l", "mine"), m("=dev-libs/a-2"), m("=dev-libs/a-2")], S, P)
    merge_case("sym-to-file", [m("=dev-libs/a-1"), ln("/etc/l", "mine"), m("=dev-libs/a-3")], S, P)
    D = {"dev-libs/a-1": pkg(conf("/etc/d", "one")), "dev-libs/a-2": pkg(conf("/etc/d/x", "two"))}
    merge_case("file-to-dir", [m("=dev-libs/a-1"), put("/etc/d", "mine"), m("=dev-libs/a-2")], D, P)
if w == "envd":
    E = {"dev-libs/a-1": pkg(conf("/opt/c/a", "one") + "\nmkdir -p \"${D}/etc/env.d\"; echo CONFIG_PROTECT=/opt/c > \"${D}/etc/env.d/50a\""),
         "dev-libs/a-2": pkg(conf("/opt/c/a", "two") + "\nmkdir -p \"${D}/etc/env.d\"; echo CONFIG_PROTECT=/opt/c > \"${D}/etc/env.d/50a\"")}
    merge_case("envd-protect", [m("=dev-libs/a-1"), put("/opt/c/a", "mine"), m("=dev-libs/a-2")], E)
if w == "names":
    E = {"dev-libs/a-1": pkg(conf("/etc/a.conf", "one") + "\n" + conf("/etc/.keep_x", "") + "\n" + conf("/etc/e", "") ),
         "dev-libs/a-2": pkg(conf("/etc/a.conf", "one") + "\n" + conf("/etc/e", "x") )}
    merge_case("same-new", [m("=dev-libs/a-1"), put("/etc/a.conf", "mine"), m("=dev-libs/a-2")], E, P)
    merge_case("preexisting-unowned", [put("/etc/a.conf", "mine"), m("=dev-libs/a-1"), m("=dev-libs/a-1")], E, P)
    merge_case("preexisting-identical", [put("/etc/a.conf", "one"), m("=dev-libs/a-1"), U("dev-libs/a")], E, P)
    merge_case("feat-off", [m("=dev-libs/a-1"), m("=dev-libs/a-2")], V("one","two"), P + f'FEATURES="{FEATURES} -config-protect-if-modified"\n')
