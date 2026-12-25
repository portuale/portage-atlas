import sys; sys.path.insert(0, "scenarios/cases"); from g25_lib import *
E = {"dev-libs/c-1": {}, "dev-libs/c-2": {"SLOT": "2"}, "dev-libs/d-1": {}, "dev-libs/d-2": {"SLOT": "2"}}
W = ["/var/lib/portage/world"]
merge_case("two slots, versioned atoms", [["=dev-libs/c-1", "=dev-libs/c-2", "--color=n", "--quiet"], ["--depclean", "--pretend", "--color=n", "--quiet"], ["--depclean", "--color=n", "--quiet"]], E, show=W)
merge_case("one at a time", [["=dev-libs/c-1", "--color=n", "--quiet"], ["=dev-libs/c-2", "--color=n", "--quiet"], ["--depclean", "--color=n", "--quiet"]], E, show=W)
merge_case("slot atoms", [["dev-libs/c:0", "dev-libs/d:2", "--color=n", "--quiet"]], E, show=W)
