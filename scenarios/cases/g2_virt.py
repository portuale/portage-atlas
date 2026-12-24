import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
eb = {"app-misc/app-1": {"EAPI": "8", "DEPEND": "virtual/jdk", "RDEPEND": "virtual/jdk"},
      "virtual/jdk-1.4": {"EAPI": "8", "SLOT": "1.4", "RDEPEND": "|| ( dev-java/gcj:1.4 )"},
      "virtual/jdk-1.5": {"EAPI": "8", "SLOT": "1.5", "RDEPEND": "|| ( dev-java/sun:1.5 )"},
      "dev-java/gcj-1.4": {"EAPI": "8", "SLOT": "1.4"}, "dev-java/sun-1.5": {"EAPI": "8", "SLOT": "1.5"}}
gcj = {"dev-java/gcj-1.4": {"EAPI": "8", "SLOT": "1.4"}}
for label, inst in (("provider-only", gcj), ("virtual+provider", {**gcj, "virtual/jdk-1.4": {"EAPI": "8", "SLOT": "1.4", "RDEPEND": "|| ( dev-java/gcj:1.4 )"}}), ("control-nothing", {})):
    print("######", label)
    case(ebuilds=eb, installed=inst, runs=[(["app-misc/app"], {}), (["app-misc/app"], {"--update": True, "--deep": True})])
# same with a flat (non ||) virtual RDEPEND, and the atom inside a consumer || group
flat = {k: dict(v) for k, v in eb.items()}
flat["virtual/jdk-1.4"]["RDEPEND"] = "dev-java/gcj:1.4"
flat["virtual/jdk-1.5"]["RDEPEND"] = "dev-java/sun:1.5"
print("###### flat virtual, provider only")
case(ebuilds=flat, installed=gcj, runs=[(["app-misc/app"], {})])
