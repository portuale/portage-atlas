import sys
from g16_lib import *
eb = {"dev-libs/a-1": {"EAPI": "8", "IUSE": "foo bar baz video_cards_x video_cards_y", "KEYWORDS": "~x86"},
      "dev-libs/b-1": {"EAPI": "8", "IUSE": "foo bar baz video_cards_x video_cards_y"}}
base = {"@P/make.defaults": 'ARCH="x86"\nACCEPT_KEYWORDS="x86"\nUSE_EXPAND="VIDEO_CARDS"\nUSE="foo"'}

def shared(label, conf, extra, atoms):
    print("#####", label)
    p = setup(ebuilds=eb, files={**base, "etc/portage/make.conf": conf})
    reload_with(p, extra)
    for a in atoms:
        p.settings.unlock(); cpv = a + "-1"
        p.settings.setcpv(cpv, mydb=p.trees[p.eroot]["porttree"].dbapi)
        print("portage setcpv", cpv, "USE:", p.settings["PORTAGE_USE"], "| VIDEO_CARDS:", p.settings.get("VIDEO_CARDS"))
        p.settings.reset(); 
        pretend(p, [a], extra=extra)
    envvars(p, ["ACCEPT_KEYWORDS", "CFLAGS", "XX", "DISTDIR", "PKGDIR"], extra)
    p.cleanup()

# environment ACCEPT_KEYWORDS adds to make.conf
shared("env ACCEPT_KEYWORDS", 'ACCEPT_KEYWORDS="~x86"', {"ACCEPT_KEYWORDS": "amd64"}, ["dev-libs/a"])
shared("control no env", 'ACCEPT_KEYWORDS="~x86"', {}, ["dev-libs/a"])
shared("env USE=-* plus VIDEO_CARDS", '', {"USE": "-* baz", "VIDEO_CARDS": "y"}, ["dev-libs/b"])
shared("conf USE=-* plus VIDEO_CARDS", 'USE="-* baz"\nVIDEO_CARDS="y"', {}, ["dev-libs/b"])
shared("export in make.conf", 'export ACCEPT_KEYWORDS="~x86"\nexport USE="bar"\nexport CFLAGS="-O3"', {}, ["dev-libs/a"])
shared("builtin vars expansion", 'XX="[${EROOT}|${ROOT}|${EPREFIX}|${PORTAGE_CONFIGROOT}|${PORTDIR}|${MYE}]"', {}, [])
