import sys
from g16_lib import *
from g16_lib import _captured, _record, _T
import subprocess, sys as S

BODY = r'''
pkg_setup() {
	echo "@@BEGIN"
	local v
	for v in $(compgen -e | LC_ALL=C sort); do printf '%s=%q\n' "$v" "${!v}"; done
	echo "@@SHELL"
	for v in PORTDIR ECLASSDIR DESTTREE INSDESTTREE AA KV KVERS PORTDIR_OVERLAY SYSROOT ESYSROOT BROOT ED EROOT D ROOT EPREFIX PKGUSE MYCONF MYPENV MYENVD MYPROF USE; do
		declare -p $v 2>/dev/null || echo "$v unset"
	done
	echo "@@END"
}
'''
def run(eapi, extra={}, files={}, confextra="", pvr="1"):
    eb = {"dev-libs/a-1": {"EAPI": eapi, "IUSE": "foo video_cards_y abi_x86_64", "MISC_CONTENT": BODY}}
    p = setup(ebuilds=eb, targetroot=True, files={
        "@P/make.defaults": 'ARCH="x86"\nACCEPT_KEYWORDS="x86"\nMYPROF="p"\nUSE_EXPAND="VIDEO_CARDS ELIBC"\nENV_UNSET="MYUNSET MYCONF2"\nUSE="foo"',
        "@P/profile.bashrc": 'echo "@@SRC profile.bashrc"',
        "etc/portage/bashrc": 'echo "@@SRC bashrc phase=$EBUILD_PHASE"',
        "etc/portage/env/dev-libs/a": 'echo "@@SRC env/dev-libs/a"',
        "etc/portage/env/dev-libs/a-1": 'echo "@@SRC env/dev-libs/a-1"',
        "etc/portage/env/dev-libs/a:0": 'echo "@@SRC env/dev-libs/a:0"',
        "etc/portage/env/dev-libs/a-1-r0": 'echo "@@SRC env/dev-libs/a-1-r0"',
        "etc/portage/env/pe.conf": 'MYPENV="pe"\nMYCONF="from-pe"\nCFLAGS="-Ope"',
        "etc/portage/package.env": "dev-libs/a pe.conf",
        "etc/profile.env": "export MYENVD='envd'",
        **files})
    with open(os.path.join(p.eroot, "etc/portage/make.conf"), "a") as f:
        f.write('MYCONF="c"\nMYCONF2="c2"\nCFLAGS="-O2"\n' + confextra)
    reload_with(p, extra)
    path = os.path.join(p.settings.repositories["test_repo"].location, "dev-libs/a/a-1.ebuild")
    out = {}
    # Portage
    cap = os.path.join(_T, "g16_cap")
    S.stdout.flush()
    old = os.dup(1), os.dup(2)
    with open(cap, "w") as f:
        os.dup2(f.fileno(), 1); os.dup2(f.fileno(), 2)
        try:
            s = portage.config(clone=p.settings)
            db = p.trees[p.settings["EROOT"]]["porttree"].dbapi
            rc = portage.doebuild(path, "setup", settings=s, tree="porttree", mydbapi=db)
        finally:
            S.stdout.flush(); os.dup2(old[0], 1); os.dup2(old[1], 2)
    out["portage"] = open(cap).read()
    # Portuale
    e = env(p, extra); e["ROOT"] = os.path.join(p.eroot, "target_root") + "/"
    e["PORTAGE_TMPDIR"] = __import__("tempfile").mkdtemp(prefix="ptmp_g16_", dir=_T)
    r = subprocess.run([os.path.join(BIN, "ebuild"), path, "setup"], capture_output=True, text=True, env=e, timeout=90)
    out["portuale"] = r.stdout + r.stderr
    _record(r.returncode, out["portuale"], ["ebuild", path, "setup"])
    parsed = {}
    for who, t in out.items():
        t = t.replace(p.eroot.rstrip("/"), "R").replace(e["PORTAGE_TMPDIR"], "PT").replace("R/var/tmp", "PT")
        src = [l for l in t.splitlines() if l.startswith("@@SRC")]
        if "@@BEGIN" not in t:
            print(who, "NO DUMP:", t[-2000:]); parsed[who] = ({}, [], src); continue
        a, b = t.split("@@BEGIN\n")[1].split("@@END")[0].split("@@SHELL\n")
        parsed[who] = (dict(l.split("=", 1) for l in a.splitlines() if "=" in l), b.splitlines(), src)
    p.cleanup()
    return parsed

def show(label, parsed):
    print("#####", label)
    (a, sa, ra), (b, sb, rb) = parsed["portage"], parsed["portuale"]
    print("sourced portage:", ra); print("sourced portuale:", rb)
    print("only portage:", {k: a[k][:80] for k in sorted(set(a) - set(b))})
    print("only portuale:", {k: b[k][:80] for k in sorted(set(b) - set(a))})
    for k in sorted(set(a) & set(b)):
        if a[k] != b[k] and k not in ("PATH", "BASH_FUNC", "_", "SHLVL"):
            print("  differ", k, "| portage", a[k][:200], "| portuale", b[k][:200])
    print("shell portage:", sa); print("shell portuale:", sb)

if __name__ == "__main__":
    extra = {"MYSHELL": "s", "MYUNSET": "u", "LC_MESSAGES": "C", "MAKEOPTS": "-j3", "TERM": "dumb"}
    for eapi in S.argv[1:] or ["8"]:
        show("EAPI " + eapi, run(eapi, extra))
