import sys
from g16_lib import *
eb = {"dev-libs/a-1": {"EAPI": "8", "IUSE": "foo bar baz qux video_cards_x video_cards_y"}}
base = {"@P/make.defaults": 'ARCH="x86"\nACCEPT_KEYWORDS="x86"\nUSE_EXPAND="VIDEO_CARDS"'}
def shared(label, files, extra={}):
    print("#####", label)
    p = setup(ebuilds=eb, files={**base, **files})
    reload_with(p, extra)
    p.settings.unlock(); p.settings.setcpv("dev-libs/a-1", mydb=p.trees[p.eroot]["porttree"].dbapi)
    print("portage USE:", p.settings["PORTAGE_USE"]); p.settings.reset()
    pretend(p, ["dev-libs/a"], extra=extra)
    p.cleanup()
shared("env file with export", {"etc/portage/env/e": 'export USE="foo"', "etc/portage/package.env": "dev-libs/a e"})
shared("env file control", {"etc/portage/env/e": 'USE="foo"', "etc/portage/package.env": "dev-libs/a e"})
shared("env file sets VIDEO_CARDS", {"etc/portage/env/e": 'VIDEO_CARDS="y"', "etc/portage/package.env": "dev-libs/a e"})
shared("env file USE -* + later", {"etc/portage/env/e": 'USE="-* bar"', "etc/portage/env/f": 'USE="qux"', "etc/portage/package.env": "*/* e\ndev-libs/a f", "etc/portage/make.conf": 'USE="foo"'})
shared("package.env vs package.use precedence", {"etc/portage/env/e": 'USE="-foo bar"', "etc/portage/package.env": "dev-libs/a e", "etc/portage/package.use": "dev-libs/a foo -bar"})
shared("env beats package.env", {"etc/portage/env/e": 'USE="foo"', "etc/portage/package.env": "dev-libs/a e"}, {"USE": "-foo"})
shared("missing env file", {"etc/portage/package.env": "dev-libs/a nope"})
shared("package.env directory and wildcard order", {"etc/portage/env/e": 'USE="foo"', "etc/portage/env/f": 'USE="-foo"', "etc/portage/package.env/10": "dev-libs/a f", "etc/portage/package.env/20": "dev-libs/* e"})
shared("package.use VIDEO_CARDS shorthand", {"etc/portage/package.use": "dev-libs/a foo VIDEO_CARDS: -* y bar", "etc/portage/make.conf": 'VIDEO_CARDS="x"'})
shared("profile package.use shorthand", {"@P/package.use": "dev-libs/a VIDEO_CARDS: y"})
shared("repo-level package.use.force / use.stable.mask", {"@R/profiles/use.force": "foo", "@R/profiles/package.use.mask": "dev-libs/a bar", "etc/portage/make.conf": 'USE="bar"'})
shared("user profile use.mask and use.force -", {"etc/portage/profile/use.mask": "foo\n-x86", "etc/portage/profile/use.force": "baz", "etc/portage/make.conf": 'USE="foo"'})
shared("USE_ORDER", {"etc/portage/make.conf": 'USE_ORDER="env:pkg:defaults:conf"\nUSE="foo"', "@P/make.defaults": 'ARCH="x86"\nACCEPT_KEYWORDS="x86"\nUSE="-foo bar"'})
shared("env.d USE and VIDEO_CARDS", {"etc/profile.env": 'export USE="foo"\nexport VIDEO_CARDS="y"'})
shared("repo make.defaults USE", {"@R/profiles/make.defaults": 'USE="qux"'})
