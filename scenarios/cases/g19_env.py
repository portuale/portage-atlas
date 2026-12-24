import os, sys
sys.path.insert(0, "scenarios"); from merge import *
def m(*a): return ["-1", "--nodeps", *a, "--color=n"]
def U(*a): return ["--unmerge", *a, "--color=n"]
def envd(files, extra=""):
    body = 'S="${WORKDIR}"\nsrc_install() {\nmkdir -p "${D}/etc/env.d"\n'
    for name, text in files.items():
        body += f"cat > \"${{D}}/etc/env.d/{name}\" <<'XXEOF'\n{text}\nXXEOF\n"
    return {"BODY": body + extra + "}"}
OUT = ("/etc/profile.env", "/etc/csh.env", "/etc/ld.so.conf", "/etc/environment.d/10-gentoo-env.conf")
def dump(label):
    def f(r):
        print(f"--- content after {label} in {os.path.basename(os.path.dirname(r))[:14]}")
        for p in OUT:
            if os.path.exists(r + p): print(f"<<{p}>>\n" + open(r + p, errors="replace").read())
    f.__name__ = "dump_" + label; return f
def put(path, text):
    def f(r):
        os.makedirs(os.path.dirname(r + path), exist_ok=True)
        with open(r + path, "w") as h: h.write(text)
    f.__name__ = f"write {path}"; return f
w = sys.argv[1]
def run(label, files, pre=(), **kw):
    merge_case(label, [*pre, m("=app-misc/e-1"), dump(label)], {"app-misc/e-1": envd(files)}, **kw)
if w == "syntax":
    run("colon-sep", {"00a": 'COLON_SEPARATED="XDG_DATA_DIRS"\nXDG_DATA_DIRS="/usr/share"', "50b": 'XDG_DATA_DIRS="/opt/share"'})
    run("space-sep", {"00a": 'SPACE_SEPARATED="FOOFLAGS"\nFOOFLAGS="a"', "50b": 'FOOFLAGS="b"'})
    run("multiline", {"50a": 'LDPATH="/opt/a:\\\n/opt/b"\nMANPATH="/m1\n/m2"\nEDITOR=vi'})
    run("export", {"50a": 'export EDITOR="vi"\nexport PATH=/opt/bin'})
    run("twoper", {"50a": 'A=1 B=2\nC="x";D=y'})
    run("escapes", {"50a": 'Q="say \\"hi\\""\nR=a\\ b\nS="x\'y"\nT=$\'\\n\''})
    run("concat", {"50a": 'V="a""b"\nW=a"b c"\n  # comment\nX=1#no\nY=${HOME}/y\nZ="$Y/z"'})
    run("broken", {"50a": 'A="unterminated', "60b": 'B=2'})
    run("names", {"5a": "N1=1", "50.bak": "N2=1", "50a~": "N3=1", "ab": "N4=1", "99-x.conf": "N5=1"})
if w == "stack":
    E = {"app-misc/e-1": envd({"50x": 'PATH="/usr/bin:/a:/b"\nCONFIG_PROTECT="/opt/x /opt/y"\nEDITOR=vi\nLDPATH=/opt/l1'}),
         "app-misc/f-1": envd({"60y": 'PATH="/usr/bin:/b:/c"\nCONFIG_PROTECT="/opt/y /opt/z"\nEDITOR=nano\nLDPATH=/opt/l2\nEMPTY=""'})}
    merge_case("stack", [m("=app-misc/f-1"), m("=app-misc/e-1"), dump("both"), U("app-misc/f"), dump("after-unmerge"), U("app-misc/e"), dump("none")], E)
if w == "ldso":
    merge_case("user-ldsoconf", [m("=app-misc/e-1"), put("/etc/ld.so.conf", "# mine\n/opt/l1\n"), m("=app-misc/f-1"), dump("comment")],
        {"app-misc/e-1": envd({"50x": "LDPATH=/opt/l1"}), "app-misc/f-1": envd({"60y": "FOO=1"})})
if w == "noenvd":
    merge_case("plain-package", [m("=app-misc/e-1"), dump("plain")], {"app-misc/e-1": {"BODY": 'S="${WORKDIR}"\nsrc_install() { insinto /usr/share/e; echo x > f; doins f; }'}})
