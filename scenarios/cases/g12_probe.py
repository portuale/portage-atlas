import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *

v = sys.argv[1]
E = {"EAPI": "8"}
def b(slot, rdep): return {"EAPI": "8", "RDEPEND": rdep, "DEPEND": rdep}
ud = [(["@world"], {"--update": True, "--deep": True})]
if v == "norevbump":  # sub-slot changed in place
    case(ud + [(["app-misc/b"], {"--oneshot": True}), (["app-misc/a"], {"--oneshot": True})],
         ebuilds={"app-misc/a-1": {"EAPI": "8", "SLOT": "0/2"}, "app-misc/b-1": b("0", "app-misc/a:=")},
         installed={"app-misc/a-1": {"EAPI": "8", "SLOT": "0/1"}, "app-misc/b-1": b("0", "app-misc/a:0/1=")},
         world=["app-misc/b"])
elif v == "revbump":  # control: same, with a revbump
    case([(["app-misc/a"], {"--oneshot": True})],
         ebuilds={"app-misc/a-1-r1": {"EAPI": "8", "SLOT": "0/2"}, "app-misc/b-1": b("0", "app-misc/a:=")},
         installed={"app-misc/a-1": {"EAPI": "8", "SLOT": "0/1"}, "app-misc/b-1": b("0", "app-misc/a:0/1=")},
         world=["app-misc/b"])
elif v == "after":  # state after Portuale's plan was merged: does the next world update repair it?
    case(ud, ebuilds={"app-misc/a-1": {"EAPI": "8", "SLOT": "0/2"}, "app-misc/b-1": b("0", "app-misc/a:=")},
         installed={"app-misc/a-1": {"EAPI": "8", "SLOT": "0/2"}, "app-misc/b-1": b("0", "app-misc/a:0/1=")},
         world=["app-misc/b"])
elif v == "downchild":  # installed child masked, older has another sub-slot
    case(ud, ebuilds={"app-misc/a-1": {"EAPI": "8", "SLOT": "0/1"}, "app-misc/a-2": {"EAPI": "8", "SLOT": "0/2"},
                      "app-misc/b-1": b("0", "app-misc/a:=")},
         installed={"app-misc/a-2": {"EAPI": "8", "SLOT": "0/2"}, "app-misc/b-1": b("0", "app-misc/a:0/2=")},
         world=["app-misc/b"], user_config={"package.mask": (">=app-misc/a-2",)})
elif v == "downparent":  # only an older parent accepts the new child
    case(ud, ebuilds={"app-misc/a-1": {"EAPI": "8", "SLOT": "0/1"}, "app-misc/a-2": {"EAPI": "8", "SLOT": "0/2"},
                      "app-misc/b-1": b("0", "app-misc/a:="), "app-misc/b-2": b("0", "<app-misc/a-2:=")},
         installed={"app-misc/a-1": {"EAPI": "8", "SLOT": "0/1"}, "app-misc/b-2": b("0", "<app-misc/a-2:0/1=")},
         world=["app-misc/b"])
elif v == "condatom":  # replacement parent has the := atom only under a flag that is off
    case(ud, ebuilds={"app-misc/a-1": {"EAPI": "8", "SLOT": "1/1"}, "app-misc/a-2": {"EAPI": "8", "SLOT": "2/2"},
                      "app-misc/b-1": {"EAPI": "8", "IUSE": "x", "RDEPEND": "app-misc/a:1= x? ( app-misc/a:= )"}},
         installed={"app-misc/a-1": {"EAPI": "8", "SLOT": "1/1"},
                    "app-misc/b-1": {"EAPI": "8", "IUSE": "x", "RDEPEND": "app-misc/a:1/1="}},
         world=["app-misc/b"])
elif v == "newslot_orand":  # || arm decides the new slot
    case(ud, ebuilds={"app-misc/a-1": {"EAPI": "8", "SLOT": "1"}, "app-misc/a-2": {"EAPI": "8", "SLOT": "2"},
                      "app-misc/b-1": {"EAPI": "8", "RDEPEND": "|| ( app-misc/a:2= app-misc/a:1= )"}},
         installed={"app-misc/a-1": {"EAPI": "8", "SLOT": "1"},
                    "app-misc/b-1": {"EAPI": "8", "RDEPEND": "app-misc/a:1/1="}},
         world=["app-misc/b"])
