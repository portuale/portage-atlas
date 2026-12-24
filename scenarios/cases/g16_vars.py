import sys
from g16_lib import *
eb = {"dev-libs/a-1": {"EAPI": "8", "IUSE": "foo bar baz video_cards_x video_cards_y abi_x86_64"}}
V = ["USE","ACCEPT_KEYWORDS","ACCEPT_LICENSE","ACCEPT_PROPERTIES","ACCEPT_RESTRICT","FEATURES","CONFIG_PROTECT",
     "CONFIG_PROTECT_MASK","USE_EXPAND","ZED","Q","R","S","T","U","W","VIDEO_CARDS","IUSE_IMPLICIT","USE_ORDER","CFLAGS","PORTAGE_BINHOST"]
p = setup(ebuilds=eb, files={
  "@P/parent": "..",
  "@P/make.defaults": 'ARCH="x86"\nACCEPT_KEYWORDS="x86"\nUSE_EXPAND="VIDEO_CARDS"\nVIDEO_CARDS="x"\nUSE="foo"\nZED="${ARCH}-z"\nCFLAGS="-O1"',
  "etc/portage/make.conf": '''DISTDIR="%s"
ZED="${ZED} more"
Q="a \\
b"
R='${ARCH}'
S=${NOPE}x
T="${HOME}/h"
U="$G16VAR|${G16VAR}"
export W="exported"
USE="bar -foo"
VIDEO_CARDS="-* y"
FEATURES="${FEATURES} foo1 -foo1 foo2"
CONFIG_PROTECT="/a /b"
CONFIG_PROTECT="${CONFIG_PROTECT} -/a /c"
ACCEPT_KEYWORDS="-* ~x86"
ACCEPT_LICENSE="-* @EULA"
ACCEPT_PROPERTIES="* -interactive"
ACCEPT_RESTRICT="-* test"''' % "/nonexistent",
  "etc/profile.env": 'export CONFIG_PROTECT="/envd"\nexport CONFIG_PROTECT_MASK="/envdm /x"\nexport USE="baz"',
})
extra={"G16VAR": "fromenv"}
reload_with(p, extra)
envvars(p, V, extra)
print("## env overrides")
extra={"G16VAR":"fromenv","USE":"-* baz","FEATURES":"-foo2 envf","ACCEPT_KEYWORDS":"x86","CONFIG_PROTECT":"-/b /e","VIDEO_CARDS":"x y","ACCEPT_LICENSE":"*"}
reload_with(p, extra)
envvars(p, V, extra)
pretend(p, ["dev-libs/a"], extra=extra)
p.cleanup()
