import sys, os; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
_orig = ResolverPlayground._create_profile
def _patched(self, *a, **k):
    _orig(self, *a, **k)
    d = os.path.join(self.eroot, "etc", "portage", "env")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "hb.conf"), "w") as f:
        f.write('USE="hb"\n')
ResolverPlayground._create_profile = _patched
eb = {"dev-libs/ft-1": {"EAPI": "8", "IUSE": "hb", "DEPEND": "hb? ( dev-libs/harf )"},
      "dev-libs/harf-1": {"EAPI": "8", "DEPEND": "dev-libs/ft"}}
# flag enabled only by package.env
case(ebuilds=eb, user_config={"package.env": ("dev-libs/ft hb.conf",)},
     runs=[(["dev-libs/harf"], {"--cycle-break": "n"})])
