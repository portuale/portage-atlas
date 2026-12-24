import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# Controls for g1_abi_binary at --backtrack=1: installed parent instead of binary; Portage without the ABI step.
from _emerge.depgraph import depgraph
p = {"EAPI": "8", "DEPEND": "dev-libs/a:=", "RDEPEND": "dev-libs/a:="}
pb = {"EAPI": "8", "DEPEND": "dev-libs/a:0/1=", "RDEPEND": "dev-libs/a:0/1="}
a1 = {"EAPI": "8", "SLOT": "0/1"}
eb = {"dev-libs/a-1": a1, "dev-libs/a-2": {"EAPI": "8", "SLOT": "0/2"},
      "dev-libs/p-1": p, "dev-libs/q-1": {"EAPI": "8", "RDEPEND": ">=dev-libs/a-2"}}
atoms = ["dev-libs/q", "dev-libs/p"]
print("######## binary parent")
case(runs=[(atoms, {"--usepkg": True, "--backtrack": 1}), (atoms, {"--usepkg": True, "--backtrack": 3})],
     ebuilds=eb, binpkgs={"dev-libs/p-1": pb, "dev-libs/a-1": a1})
print("######## control: installed parent")
case(runs=[(atoms, {"--backtrack": 1})], ebuilds=eb, installed={"dev-libs/p-1": pb, "dev-libs/a-1": a1})
print("######## control: Portage without _slot_conflict_backtrack_abi")
depgraph._slot_conflict_backtrack_abi = lambda *a: False
case(runs=[(atoms, {"--usepkg": True, "--backtrack": 1})], ebuilds=eb, binpkgs={"dev-libs/p-1": pb, "dev-libs/a-1": a1})
