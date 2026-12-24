import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
import both
both._flags = lambda o: [k if x is True else f"{k}={x}" for k, v in o.items() for x in (v if isinstance(v, list) else [v])]
E = {"EAPI": "8"}
def D(x): return {"EAPI": "8", "DEPEND": x}

print("##### A: chain a -> b -> c (build deps), only c upgraded; control = direct parent b")
case(ebuilds={"dev-libs/c-1": E, "dev-libs/c-2": E, "dev-libs/b-1": D("dev-libs/c"), "dev-libs/a-1": D("dev-libs/b")},
     installed={"dev-libs/c-1": E, "dev-libs/b-1": D("dev-libs/c"), "dev-libs/a-1": D("dev-libs/b")},
     world=["dev-libs/a"],
     runs=[(["@world"], {"--update": True, "--deep": True, "--rebuild-if-unbuilt": True}),
           (["@world"], {"--update": True, "--deep": True})])

print("##### B: b depends on c:1, only new slot c:2 is merged; b must not rebuild")
ebuilds = {"dev-libs/c-1": {"EAPI": "8", "SLOT": "1"}, "dev-libs/c-2": {"EAPI": "8", "SLOT": "2"},
           "dev-libs/b-1": D("dev-libs/c:1")}
installed = {"dev-libs/c-1": {"EAPI": "8", "SLOT": "1"}, "dev-libs/b-1": D("dev-libs/c:1")}
case(ebuilds=ebuilds, installed=installed, world=["dev-libs/b", "dev-libs/c:1"],
     runs=[(["dev-libs/c:2", "@world"], {"--update": True, "--deep": True, "--rebuild-if-unbuilt": True}),
           (["dev-libs/c:2", "@world"], {"--update": True, "--deep": True, "--rebuild-if-new-ver": True})])

print("##### C: --rebuild-exclude / --rebuild-ignore with a slot atom")
case(ebuilds={"dev-libs/c-1": E, "dev-libs/c-2": E, "dev-libs/b-1": D("dev-libs/c")},
     installed={"dev-libs/c-1": E, "dev-libs/b-1": D("dev-libs/c")}, world=["dev-libs/b"],
     runs=[(["@world"], {"--update": True, "--deep": True, "--rebuild-if-unbuilt": True, "--rebuild-exclude": ["dev-libs/b:0"]}),
           (["@world"], {"--update": True, "--deep": True, "--rebuild-if-unbuilt": True, "--rebuild-ignore": ["dev-libs/c:0"]}),
           (["@world"], {"--update": True, "--deep": True, "--rebuild-if-unbuilt": True, "--rebuild-exclude": ["dev-libs/b"]}),
           (["@world"], {"--update": True, "--deep": True, "--rebuild-if-unbuilt": True, "--backtrack": 0})])
