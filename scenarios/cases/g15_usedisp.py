import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
import both
E="8"
eb = {"app/a-3": {"EAPI": E, "IUSE": "x"}}
for lines in [(">=app/a-2 -x", ">=app/a-1 x"), (">=app/a-1 x", ">=app/a-2 -x")]:
    print("########", lines)
    p = both._playground(dict(ebuilds=eb, user_config={"package.use": lines}))
    try:
        r = p.run(["app/a"])
        s = p.settings; s = __import__("portage").config(clone=s); s.setcpv("app/a-3", mydb=p.trees[p.eroot]["porttree"].dbapi)
        print("--- portage USE has x:", "x" in s["PORTAGE_USE"].split())
        both._portuale(p, ["--pretend", "--verbose", "--color=n", "app/a"])
    finally:
        p.cleanup()
