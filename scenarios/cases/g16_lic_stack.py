import sys
from g16_lib import *
eb = {"dev-libs/a-1": {"EAPI": "8", "LICENSE": "FREE"}, "dev-libs/e-1": {"EAPI": "8", "LICENSE": "MyEULA"}}
def shared(label, files):
    print("#####", label)
    p = setup(ebuilds=eb, files={"@P/make.defaults": 'ARCH="x86"\nACCEPT_KEYWORDS="x86"', **files})
    pretend(p, ["dev-libs/a", "dev-libs/e"])
    p.cleanup()
G = "@R/profiles/license_groups"
# adding one license, without "-*"
shared("make.conf adds one license", {G: "EULA MyEULA", "etc/portage/make.conf": 'ACCEPT_LICENSE="MyEULA"'})
shared("control: nothing set, e refused", {G: "EULA MyEULA"})
shared("profile default * -@EULA, make.conf adds one", {G: "EULA MyEULA", "@P/make.defaults": 'ARCH="x86"\nACCEPT_KEYWORDS="x86"\nACCEPT_LICENSE="* -@EULA"', "etc/portage/make.conf": 'ACCEPT_LICENSE="MyEULA"'})
shared("gentoo base profile default, make.conf adds one", {G: "EULA MyEULA\nFREE FREE", "@P/make.defaults": 'ARCH="x86"\nACCEPT_KEYWORDS="x86"\nACCEPT_LICENSE="-* @FREE"', "etc/portage/make.conf": 'ACCEPT_LICENSE="MyEULA"'})
