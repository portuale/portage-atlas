import sys; sys.path.insert(0, "scenarios/cases"); from g25_lib import *
E = {
 "dev-libs/a-1": {"RDEPEND": "dev-libs/b"},
 "dev-libs/b-1": {}, "dev-libs/b-2": {"SLOT": "2"},
 "dev-libs/c-1": {"PDEPEND": "dev-libs/a"}, "dev-libs/c-2": {"SLOT": "2"},
 "dev-libs/bd-1": {}, "dev-libs/user-1": {"DEPEND": "dev-libs/bd", "RDEPEND": "dev-libs/b:0"},
}
ins = [["=dev-libs/c-1", "=dev-libs/c-2", "=dev-libs/b-2", "=dev-libs/user-1", "--color=n", "--quiet"]]
merge_case("info-dc", ins + [
  ["--depclean", "--pretend", "--color=n"],
  ["--depclean", "--pretend", "--verbose", "dev-libs/b", "--color=n"],
  ["--depclean", "--pretend", "--with-bdeps=n", "--color=n"],
  ["--depclean", "--pretend", "--exclude", "dev-libs/b", "--color=n"],
  ["--depclean", "--pretend", "--quiet", "--color=n"],
  ["--depclean", "--pretend", "nothing/here", "--color=n"],
  ["--depclean", "--pretend", "a", "--color=n"],
  ["--prune", "--pretend", "--color=n"],
  ["--prune", "--pretend", "--verbose", "dev-libs/c", "--color=n"],
  ["--prune", "--pretend", "--nodeps", "--color=n"],
  ["--unmerge", "--pretend", "dev-libs/b", "--color=n"],
  ["--unmerge", "--pretend", "b", "--color=n"],
  ["--clean", "--pretend", "--color=n"],
  ["--deselect", "--pretend", "dev-libs/c:2", "--color=n"],
  ["--deselect", "--pretend", "c", "--color=n"],
  ["--deselect", "dev-libs/*", "--pretend", "--color=n"],
  ["--depclean", "--color=n"],
], E, show=["/var/lib/portage/world"])
