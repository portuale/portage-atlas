import sys
from g16_lib import *
eb = {"dev-libs/a-1": {"EAPI": "8", "RESTRICT": "test"}, "dev-libs/p-1": {"EAPI": "8", "PROPERTIES": "live"}}
def shared(label, conf):
    print("#####", label)
    p = setup(ebuilds=eb, files={"@P/make.defaults": 'ARCH="x86"\nACCEPT_KEYWORDS="x86"', "etc/portage/make.conf": conf})
    pretend(p, ["dev-libs/a", "dev-libs/p"])
    p.cleanup()
shared("make.conf removes one token only", 'ACCEPT_RESTRICT="-bindist"\nACCEPT_PROPERTIES="-interactive"')
shared("control", '')
