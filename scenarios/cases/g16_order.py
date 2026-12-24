import sys
from g16_lib import *
eb = {"dev-libs/a-1": {"EAPI": "8", "IUSE": "foo"}}
def shared(label, files={}, extra={}):
    print("#####", label)
    p = setup(ebuilds=eb, files={"@P/make.defaults": 'ARCH="x86"\nACCEPT_KEYWORDS="x86"', **files})
    p.settings.unlock(); p.settings.setcpv("dev-libs/a-1", mydb=p.trees[p.eroot]["porttree"].dbapi); print("portage USE:", p.settings["PORTAGE_USE"]); p.settings.reset()
    pretend(p, ["dev-libs/a"], extra=extra)
    p.cleanup()
shared("package.use: specific line first, wildcard after", {"etc/portage/package.use": "dev-libs/a -foo\ndev-libs/* foo"})
shared("package.use: version atom before plain atom", {"etc/portage/package.use": "=dev-libs/a-1 -foo\ndev-libs/a foo"})
shared("control: plain before version", {"etc/portage/package.use": "dev-libs/a foo\n=dev-libs/a-1 -foo"})
shared("profile package.use specific first", {"@P/package.use": "=dev-libs/a-1 -foo\ndev-libs/a foo"})
