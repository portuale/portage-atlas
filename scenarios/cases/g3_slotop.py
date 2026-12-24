import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E=lambda **k: {"EAPI":"8", **k}
def go(t, ebuilds, atoms=["@world"], opts={"--update":True,"--deep":True}, **kw):
    print("#########", t); case(runs=[(atoms, opts)], ebuilds=ebuilds, **kw)
UD={"--update":True,"--deep":True}
C={"dev-libs/c-1":E(SLOT="0/1"), "dev-libs/c-2":E(SLOT="0/2")}
P={"app-misc/p-1":E(DEPEND="dev-libs/c:=",RDEPEND="dev-libs/c:=")}
B1={"EAPI":"8","DEPEND":"dev-libs/c:0/1=","RDEPEND":"dev-libs/c:0/1="}
B2={"EAPI":"8","DEPEND":"dev-libs/c:0/2=","RDEPEND":"dev-libs/c:0/2="}
I1={"app-misc/p-1":B1}
W=["app-misc/p"]
go("a broken installed parent", {**C,**P}, installed={**I1,"dev-libs/c-2":E(SLOT="0/2")}, world=W)
for o in ({"--usepkgonly":True}, {"--usepkg":True}):
    go(f"b broken installed, binary replacement, no ebuild p {o}", C, installed={**I1,"dev-libs/c-2":E(SLOT="0/2")}, world=W, binpkgs={"app-misc/p-1":{**B2,"BUILD_ID":"2"},"dev-libs/c-2":E(SLOT="0/2")}, opts={**UD,**o})
go("c usepkgonly update child, newer binary parent build", {}, installed={**I1,"dev-libs/c-1":E(SLOT="0/1")}, world=W, binpkgs={"app-misc/p-1":{**B2,"BUILD_ID":"2","BUILD_TIME":"2"},"dev-libs/c-2":E(SLOT="0/2")}, opts={**UD,"--usepkgonly":True})
go("d usepkgonly new install, newest binary unsatisfied", {}, atoms=["app-misc/p"], opts={"--usepkgonly":True}, binpkgs={"app-misc/p-2":B2, "app-misc/p-1":B1, "dev-libs/c-1":E(SLOT="0/1")})
go("e usepkg binary parent unsatisfied", {"dev-libs/c-1":E(SLOT="0/1"), **P}, atoms=["app-misc/p"], opts={"--usepkg":True}, binpkgs={"app-misc/p-1":B2})
go("f binary only built against old, update", {**C,**P}, installed={**I1,"dev-libs/c-1":E(SLOT="0/1")}, world=["app-misc/p","dev-libs/c"], binpkgs={"app-misc/p-1":B1}, opts={**UD,"--usepkg":True})
many={f"app-misc/p-{i}":B1 for i in range(1,6)}
ps={f"app-misc/p-{i}":P["app-misc/p-1"] for i in range(1,6)}
for bt in (2,3,20):
    go(f"g many similar binaries backtrack={bt}", {**C,**ps}, installed={"app-misc/p-1":B1,"dev-libs/c-1":E(SLOT="0/1")}, world=["app-misc/p","dev-libs/c"], binpkgs=many, opts={**UD,"--usepkg":True,"--backtrack":bt})
go("h usepkgonly all old builds plus new", {}, installed={**I1,"dev-libs/c-1":E(SLOT="0/1")}, world=["app-misc/p","dev-libs/c"], binpkgs={"app-misc/p-2":B1,"app-misc/p-3":B2,"dev-libs/c-2":E(SLOT="0/2")}, opts={**UD,"--usepkgonly":True})
