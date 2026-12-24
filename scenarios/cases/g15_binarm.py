import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E="8"
def E_(**kw): return dict(EAPI=E, **kw)
x = {"app/p-1": E_(RDEPEND="|| ( app/a app/b )"), "app/a-1": E_()}
print("######## usepkg, arm b binary only")
case(runs=[(["app/p"], {"--usepkg": True})], ebuilds={"app/p-1": x["app/p-1"], "app/a-1": E_(KEYWORDS="~x86")}, binpkgs={"app/b-1": E_()})
print("######## usepkgonly")
case(runs=[(["app/p"], {"--usepkgonly": True})], ebuilds=x, binpkgs={"app/b-1": E_(), "app/p-1": E_(RDEPEND="|| ( app/a app/b )")})
both_eb = {"app/p-1": E_(RDEPEND="|| ( app/a app/b )"), "app/a-1": E_(), "app/b-1": E_()}
bins = {"app/b-1": E_(), "app/p-1": E_(RDEPEND="|| ( app/a app/b )")}
print("######## usepkgonly, both have ebuilds, only b has a binary")
case(runs=[(["app/p"], {"--usepkgonly": True})], ebuilds=both_eb, binpkgs=bins)
print("######## control: b listed first")
bins2 = {"app/b-1": E_(), "app/p-1": E_(RDEPEND="|| ( app/b app/a )")}
case(runs=[(["app/p"], {"--usepkgonly": True})], ebuilds={**both_eb, "app/p-1": E_(RDEPEND="|| ( app/b app/a )")}, binpkgs=bins2)
