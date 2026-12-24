import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *

# user set nesting @system / a missing set; portage's dynamic sets given on the command line
eb = {"app-misc/a-1": {"EAPI": "8"}, "app-misc/a-2": {"EAPI": "8"},
      "sys-apps/sysp-1": {"EAPI": "8"}}
inst = {"app-misc/a-1": {"EAPI": "8"}}
which = sys.argv[1] if len(sys.argv) > 1 else "nested"
if which == "nested":
    case([(["@mine"], {}), (["@flat"], {})], ebuilds=eb, installed=inst,
         profile={"packages": ("*sys-apps/sysp",)},
         sets={"mine": ("@system", "app-misc/a"), "flat": ("app-misc/a",)})
elif which == "dynamic":
    case([(["@module-rebuild"], {}), (["@live-rebuild"], {}), (["@golang-rebuild"], {}),
          (["@changed-deps"], {}), (["@x11-module-rebuild"], {}), (["@unavailable"], {})],
         ebuilds=eb, installed=inst)
else:
    case([(["@world"], {"--update": True, "--deep": True}), (["@mine"], {})],
         ebuilds=eb, installed=inst, world=["app-misc/a"], world_sets=["@gone"],
         sets={"mine": ("@gone", "app-misc/a")})
