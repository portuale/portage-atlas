import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *

# --nodeps with two arguments of one slot: no backtracking may happen
case([(["=app-misc/a-1", "=app-misc/a-2"], {"--nodeps": True}),
      (["=app-misc/a-1", "=app-misc/a-2"], {"--backtrack": "0"}),
      (["=app-misc/a-1", "=app-misc/a-2"], {})],
     ebuilds={"app-misc/a-1": {"EAPI": "8"}, "app-misc/a-2": {"EAPI": "8"}})
# control: --backtrack=0 given explicitly, and an unversioned + versioned argument
case([(["=app-misc/a-1", "=app-misc/a-2"], {"--nodeps": True, "--backtrack": 0}),
      (["app-misc/a", "=app-misc/a-1"], {"--nodeps": True})],
     ebuilds={"app-misc/a-1": {"EAPI": "8"}, "app-misc/a-2": {"EAPI": "8"}})
