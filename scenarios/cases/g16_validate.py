import sys
from g16_lib import *
from g16_lib import _captured
eb = {"dev-libs/a-1": {"EAPI": "8", "KEYWORDS": "x86"}}
def shared(label, files={}, nolink=False):
    print("#####", label)
    p = setup(ebuilds=eb, files={"@R/profiles/arch.list": "x86\namd64", **files})
    if nolink:
        os.unlink(os.path.join(p.eroot, "etc/portage/make.profile"))
        with _captured() as b:
            p.reload_config()
        print("portage load:", b.getvalue())
    with _captured() as b:
        p.settings.validate()
    print("--- portage validate:", b.getvalue().strip())
    rc, o, e = q(p, "emerge", "--pretend", "--color=n", "dev-libs/a")
    print("--- portuale rc", rc); print((o + e)[-1500:])
    p.cleanup()
C = "etc/portage/make.conf"
shared("control")
shared("bad keyword", {C: 'ACCEPT_KEYWORDS="x86 amd46 ~x68"'})
shared("bad binpkg", {C: 'BINPKG_FORMAT="zip"\nBINPKG_COMPRESS="zstdd"'})
shared("no profile link", nolink=True)
shared("profile is a plain dir without files", {"etc/portage/x/keep": "", "@R/profiles/empty/eapi": "8"}, nolink=True)
shared("syntax error make.conf: unterminated quote", {C: 'ACCEPT_KEYWORDS="x86"\nUSE="foo\nCFLAGS=-O2'})
shared("syntax error make.conf: stray words", {C: 'ACCEPT_KEYWORDS="x86"\nUSE= foo bar\n-O2\nif true; then X=1; fi'})
shared("source missing", {C: 'source /etc/portage/nothere.conf'})
shared("invalid package.use atom", {"etc/portage/package.use": "not_an_atom foo\ndev-libs/a::: x"})
shared("invalid package.mask atom", {"etc/portage/package.mask": "dev-libs/a-1\n>=dev-libs/a"})
shared("invalid package.license / accept_keywords / env atom", {"etc/portage/package.license": "bad MIT", "etc/portage/package.accept_keywords": "dev-libs/a-1", "etc/portage/package.env": "nocat e", "etc/portage/env/e": ""})
