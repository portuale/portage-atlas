import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# installed y needs "|| ( <lib-2 z )", z not installed; x bound to lib:0/1=
def go(title, with_x=True, opts=None):
    print("#####", title)
    E = "8"; ydep = "|| ( <dev-libs/lib-2 dev-libs/z )"
    eb = {"dev-libs/lib-1": {"EAPI": E, "SLOT": "0/1"}, "dev-libs/lib-2": {"EAPI": E, "SLOT": "0/2"},
          "dev-libs/y-1": {"EAPI": E, "RDEPEND": ydep}, "dev-libs/z-1": {"EAPI": E}}
    inst = {"dev-libs/lib-1": {"EAPI": E, "SLOT": "0/1"}, "dev-libs/y-1": {"EAPI": E, "RDEPEND": ydep}}
    world = ["dev-libs/y"]
    if with_x:
        eb["dev-libs/x-1"] = {"EAPI": E, "RDEPEND": "dev-libs/lib:="}
        inst["dev-libs/x-1"] = {"EAPI": E, "RDEPEND": "dev-libs/lib:0/1="}
        world.append("dev-libs/x")
    case(runs=[(["dev-libs/lib"], opts or {"--update": True})], ebuilds=eb, installed=inst, world=world)
go("with := consumer")
go("control: without := consumer", with_x=False)
go("with := consumer, --oneshot lib", opts={"--oneshot": True})
go("with := consumer, complete-graph", opts={"--update": True, "--complete-graph": True})
