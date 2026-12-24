import sys
from g16_lib import *
eb = {"dev-libs/a-1": {"EAPI": "8", "IUSE": "foo video_cards_x video_cards_y", "LICENSE": "MIT"}}
def shared(label, files={}, extra={}):
    print("#####", label)
    p = setup(ebuilds=eb, files={"@P/make.defaults": 'ARCH="x86"\nACCEPT_KEYWORDS="x86"\nUSE_EXPAND="VIDEO_CARDS"', **files})
    reload_with(p, extra)
    p.settings.unlock(); p.settings.setcpv("dev-libs/a-1", mydb=p.trees[p.eroot]["porttree"].dbapi)
    print("portage USE:", p.settings["PORTAGE_USE"]); p.settings.reset()
    pretend(p, ["dev-libs/a"], extra=extra)
    p.cleanup()
C = "etc/portage/make.conf"
shared("env VIDEO_CARDS without -*", {}, {"VIDEO_CARDS": "y"})
shared("ACCEPT_LICENSE without env", {C: 'ACCEPT_LICENSE="-* MIT"'})
shared("package.env order: one file, specific line first", {"etc/portage/env/on": 'USE="foo"', "etc/portage/env/off": 'USE="-foo"', "etc/portage/package.env": "dev-libs/a off\ndev-libs/* on"})
shared("package.env order control: wildcard first", {"etc/portage/env/on": 'USE="foo"', "etc/portage/env/off": 'USE="-foo"', "etc/portage/package.env": "dev-libs/* on\ndev-libs/a off"})
shared("repo mask alone", {"@R/profiles/package.mask": "dev-libs/a"})
