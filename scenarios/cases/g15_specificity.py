import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
E="8"
eb = {"app/a-3": {"EAPI": E, "IUSE": "x"}}
for t, lines in [("near_first", (">=app/a-2 -x", ">=app/a-1 x")), ("control_near_last", (">=app/a-1 x", ">=app/a-2 -x")),
                 ("wild_first", ("app/* -x", "*/a x")), ("wild_control", ("*/a x", "app/* -x"))]:
    print("########", t, lines)
    case(runs=[(["app/a"], {})], ebuilds=eb, user_config={"package.use": lines})
