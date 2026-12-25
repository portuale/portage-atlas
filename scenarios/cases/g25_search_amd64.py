import sys; sys.path.insert(0, "scenarios/cases"); from g25_lib import *
import hashlib
merge.FEATURES += " -news"
_i = merge.Side.__init__
def _side(self, who, ebuilds, make_conf, config):
    _i(self, who, ebuilds, make_conf, config)
    merge._write(self.repo + "/profiles/p/make.defaults", 'ARCH="amd64"\nACCEPT_KEYWORDS="amd64"')
    merge._write(self.repo + "/profiles/arch.list", "amd64")
    if CACHE["on"]:
        for cpv, spec in ebuilds.items():
            cat, pf = cpv.split("/"); pn = pf.rsplit("-", 1)[0]
            md5 = hashlib.md5(open(f"{self.repo}/{cat}/{pn}/{pf}.ebuild", "rb").read()).hexdigest()
            s = {"EAPI": "8", "SLOT": "0", "DESCRIPTION": "x", **spec}
            merge._write(f"{self.repo}/metadata/md5-cache/{cpv}", "DEFINED_PHASES=-\n" + "".join(f"{k}={v}\n" for k, v in sorted(s.items()) if v) + f"_md5_={md5}\n")
merge.Side.__init__ = _side
E = {
 "dev-libs/ok-1": {"KEYWORDS": "amd64", "HOMEPAGE": "http://ok.example", "LICENSE": "", "DESCRIPTION": "plain stable"},
 "dev-libs/testing-1": {"KEYWORDS": "~amd64", "DESCRIPTION": "testing only"},
 "dev-libs/pmasked-1": {"KEYWORDS": "amd64", "DESCRIPTION": "package masked"},
 "dev-libs/eula-1": {"KEYWORDS": "amd64", "LICENSE": "EULA", "DESCRIPTION": "eula"},
 "dev-libs/unmasked-1": {"KEYWORDS": "~amd64", "DESCRIPTION": "accepted by package.accept_keywords"},
 "dev-libs/two-1": {"KEYWORDS": "amd64", "DESCRIPTION": "old stable", "HOMEPAGE": "http://one.example"},
 "dev-libs/two-2": {"KEYWORDS": "~amd64", "DESCRIPTION": "new testing", "HOMEPAGE": "http://two.example"},
}
cfg = {"package.mask": "dev-libs/pmasked", "package.accept_keywords": "dev-libs/unmasked ~amd64"}
CACHE = {"on": False}
steps = [["--search", "%dev-libs/", "--color=n"],
         ["=dev-libs/ok-1", "--buildpkg", "--quiet", "--color=n"],
         ["--search", "%ok", "--usepkgonly", "--color=n"],
         ["--search", "%ok", "--quiet", "--color=n"]]
merge_case("nocache", steps, E, make_conf='ACCEPT_LICENSE="* -EULA"\n', config=cfg)
CACHE["on"] = True
merge_case("cache", steps[:1], E, make_conf='ACCEPT_LICENSE="* -EULA"\n', config=cfg)
