import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E = {"EAPI": "8"}
def D(x): return {"EAPI": "8", "DEPEND": x}
def B(x, t="1"): return {"EAPI": "8", "DEPEND": x, "BUILD_TIME": t}
eb = {"dev-libs/c-1": E, "dev-libs/c-2": E, "dev-libs/b-1": D("dev-libs/c")}

print("##### A: installed parent b has a (stale) binary; c built from source")
case(ebuilds=eb, installed={"dev-libs/c-1": E, "dev-libs/b-1": D("dev-libs/c")},
     binpkgs={"dev-libs/b-1": B("dev-libs/c")}, world=["dev-libs/b"],
     runs=[(["@world"], {"--update": True, "--deep": True, "--usepkg": True, "--with-bdeps": "y", "--rebuild-if-unbuilt": True}),
           (["@world"], {"--update": True, "--deep": True, "--usepkg": True, "--with-bdeps": "y"})])

print("##### B: new (not installed) parent b only as binary + ebuild; c built from source")
case(ebuilds=eb, installed={"dev-libs/c-1": E}, binpkgs={"dev-libs/b-1": B("dev-libs/c")},
     runs=[(["dev-libs/b"], {"--update": True, "--deep": True, "--usepkg": True, "--with-bdeps": "y", "--rebuild-if-unbuilt": True}),
           (["dev-libs/b"], {"--update": True, "--deep": True, "--usepkg": True, "--with-bdeps": "y"})])

print("##### C: binhost has a newer build of installed parent b; c comes as binary")
case(ebuilds=eb, installed={"dev-libs/c-1": E, "dev-libs/b-1": B("dev-libs/c", "1")},
     binpkgs={"dev-libs/b-1": B("dev-libs/c", "5"), "dev-libs/c-2": E}, world=["dev-libs/b"],
     runs=[(["@world"], {"--update": True, "--deep": True, "--usepkg": True, "--with-bdeps": "y", "--rebuild-if-new-ver": True}),
           (["@world"], {"--update": True, "--deep": True, "--usepkg": True, "--with-bdeps": "y"})])
