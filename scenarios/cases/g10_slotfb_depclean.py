# Portage depclean result (both.case cannot print it) and Portuale's, same playground (10.2)
import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
import both
e = {"dev-libs/a-1": {"SLOT": "1", "EAPI": "8"}, "dev-libs/b-1": {"RDEPEND": "dev-libs/a:1", "EAPI": "8"},
     "dev-libs/c-1": {"EAPI": "8"}}
for label, slot in (("recorded SLOT 0", "0"), ("control: recorded SLOT 1", "1")):
    print("#####", label)
    p = both._playground(dict(ebuilds=e, world=["dev-libs/b"], installed={
        "dev-libs/a-1": {"SLOT": slot, "EAPI": "8"}, "dev-libs/b-1": {"RDEPEND": "dev-libs/a:1", "EAPI": "8"},
        "dev-libs/c-1": {"EAPI": "8"}}))
    try:
        with both._captured() as buf:
            r = p.run([], action="depclean")
        print("--- portage: success", r.success, "cleanlist", getattr(r, "cleanlist", None))
        both._portuale(p, ["--depclean", "--pretend", "--color=n"])
        both._portuale(p, ["--pretend", "--color=n", "--update", "--newuse", "--deep", "--with-bdeps=y", "@world"])
    finally:
        p.cleanup()
