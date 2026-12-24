import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E = lambda **k: {"EAPI": "8", **k}
w = sys.argv[1]
eb = {"dev-libs/a-1": E(DEPEND="dev-libs/b:=", RDEPEND="dev-libs/b:="), "dev-libs/b-1": E(SLOT="0/1"), "dev-libs/b-2": E(SLOT="0/2")}
binA1 = E(DEPEND="dev-libs/b:0/1=", RDEPEND="dev-libs/b:0/1=")
U = {"--update": True, "--deep": True, "--usepkg": True}
if w == "bins":  # binary parent and binary child of the old sub-slot, nothing installed
    case(ebuilds=eb, binpkgs={"dev-libs/a-1": binA1, "dev-libs/b-1": E(SLOT="0/1")},
         runs=[(["dev-libs/a"], {"--usepkg": True}), (["dev-libs/a", "dev-libs/b"], U), (["dev-libs/a", ">=dev-libs/b-2"], U)])
if w == "similar":  # two binary builds of the parent with the same stale dep
    case(ebuilds=eb, binpkgs=[("dev-libs/a-1", {**binA1, "BUILD_ID": "1", "BUILD_TIME": "1"}), ("dev-libs/a-1", {**binA1, "BUILD_ID": "2", "BUILD_TIME": "2"})],
         runs=[(["dev-libs/a", ">=dev-libs/b-2"], U), (["dev-libs/a", ">=dev-libs/b-2"], {**U, "--backtrack": 1})])
if w == "bins_ctl":  # same, with b-1 installed (control), and without the binary of a (control)
    case(ebuilds=eb, binpkgs={"dev-libs/a-1": binA1}, installed={"dev-libs/b-1": E(SLOT="0/1")}, world=["dev-libs/b"],
         runs=[(["dev-libs/a", "dev-libs/b"], U)])
if w == "bins_bare":  # nothing installed, no binary of b
    case(ebuilds=eb, binpkgs={"dev-libs/a-1": binA1}, runs=[(["dev-libs/a", "dev-libs/b"], U), (["dev-libs/a", "dev-libs/b"], {"--usepkg": True, "--update": True})])
if w == "newparent":  # installed b-1, new parent a only available as a stale binary (+ ebuild)
    rd = {"dev-libs/a-1": E(RDEPEND="dev-libs/b:=", DEPEND="dev-libs/b:="), "dev-libs/b-1": E(SLOT="0/1"), "dev-libs/b-2": E(SLOT="0/2")}
    case(ebuilds=rd, binpkgs={"dev-libs/a-1": binA1}, installed={"dev-libs/b-1": E(SLOT="0/1")}, world=["dev-libs/b"],
         runs=[(["dev-libs/a"], {"--usepkg": True}), (["dev-libs/a"], U), (["dev-libs/a", "@world"], U),
               (["dev-libs/a", ">=dev-libs/b-2"], {"--usepkg": True}), (["dev-libs/a", "dev-libs/b"], {"--usepkg": True, "--update": True})])
if w == "world":  # ordinary -uDk @world: a-0 -> a-1 (stale binary), b-1 -> b-2
    rd = {"dev-libs/a-1": E(RDEPEND="dev-libs/b:=", DEPEND="dev-libs/b:="), "dev-libs/b-1": E(SLOT="0/1"), "dev-libs/b-2": E(SLOT="0/2")}
    case(ebuilds=rd, binpkgs={"dev-libs/a-1": binA1}, installed={"dev-libs/a-0": E(), "dev-libs/b-1": E(SLOT="0/1")}, world=["dev-libs/a", "dev-libs/b"],
         runs=[(["@world"], U), (["@world"], {**U, "--with-bdeps": "y"}), (["@world"], {"--update": True, "--deep": True})])
