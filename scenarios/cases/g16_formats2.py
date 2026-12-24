import sys
from g16_lib import *
eb = {"dev-libs/a-1": {"EAPI": "8", "IUSE": "foo bar"}, "app-misc/s-1": {"EAPI": "8"}}
def shared(label, files, atoms=["dev-libs/a"]):
    print("#####", label)
    p = setup(ebuilds=eb, files={"@P/make.defaults": 'ARCH="x86"\nACCEPT_KEYWORDS="x86"', **files})
    pretend(p, atoms)
    p.cleanup()
L = "@R/metadata/layout.conf"
shared("portage-2 parent colon", {L: "masters =\nprofile-formats = portage-2", "@R/profiles/feat/x/use.force": "foo", "@P/parent": "..\n:feat/x"})
shared("colon without portage-2", {L: "masters =", "@R/profiles/feat/x/use.force": "foo", "@P/parent": "..\n:feat/x"})
shared("profile dir files, portage-1", {L: "masters =\nprofile-formats = portage-1", "@P/use.force/10": "foo", "@P/package.use/10": "dev-libs/a bar"})
shared("profile dir files, eapi 0 without format", {L: "masters =", "@P/use.force/10": "foo", "@P/package.use/10": "dev-libs/a bar"})
shared("eapi 7 profile dirs", {L: "masters =", "@P/eapi": "7", "@P/use.force/10": "foo", "@P/package.use/10": "dev-libs/a bar", "@P/package.mask/x": "dev-libs/a"})
shared("profile packages / -atom", {"@P/packages": "*app-misc/s", "@R/profiles/default/linux/packages": "*app-misc/s"}, ["@system"])
shared("profile_eapi_when_unspecified", {L: "masters =\nprofile_eapi_when_unspecified = 7", "@P/use.force/10": "foo"})
shared("use.stable.force eapi 0 profile", {"@P/use.stable.force": "foo", "@P/eapi": "0"})
shared("use.stable.force eapi 7 profile", {"@P/use.stable.force": "foo", "@P/eapi": "7"})
shared("repo package.mask removal -atom", {"@R/profiles/package.mask": "dev-libs/a", "@P/package.mask": "-dev-libs/a"})
