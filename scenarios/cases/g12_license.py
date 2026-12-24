import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *

# newer version hidden only because of its LICENSE: is the user told why nothing updates?
new = {"app-misc/a-1": {"EAPI": "8", "LICENSE": "OK"},
       "app-misc/a-2": {"EAPI": "8", "LICENSE": "EVIL"}}
if len(sys.argv) > 1:  # control: held back by keyword instead
    new["app-misc/a-2"] = {"EAPI": "8", "LICENSE": "OK", "KEYWORDS": "~x86"}
case([(["@world"], {"--update": True, "--deep": True}), (["app-misc/a"], {"--update": True}),
      (["@world"], {"--update": True, "--autounmask": "n"})],
     ebuilds=new, installed={"app-misc/a-1": {"EAPI": "8", "LICENSE": "OK"}},
     world=["app-misc/a"], profile={},
     user_config={"make.conf": ('ACCEPT_LICENSE="-* OK"',)})
