import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# Control: same as g1_ignored_binary, with and without Portage's _ignored_binaries_autounmask_backtrack.
from _emerge.depgraph import depgraph
b = {"EAPI": "8", "IUSE": "foo"}
kw = dict(ebuilds={"dev-libs/a-1": {"EAPI": "8", "RDEPEND": "dev-libs/b[foo]"}, "dev-libs/b-1": b},
          binpkgs={"dev-libs/b-1": dict(b, USE="foo")})
orig = depgraph._ignored_binaries_autounmask_backtrack
def traced(self):
    r = orig(self); print("TRACE ignored_binaries_autounmask_backtrack ->", r); return r
depgraph._ignored_binaries_autounmask_backtrack = traced
case(runs=[(["dev-libs/a"], {"--usepkg": True})], **kw)
print("######## Portage with the function disabled")
depgraph._ignored_binaries_autounmask_backtrack = lambda self: False
case(runs=[(["dev-libs/a"], {"--usepkg": True})], **kw)
