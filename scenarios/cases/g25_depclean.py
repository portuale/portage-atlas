import sys, os, shutil; sys.path.insert(0, "scenarios/cases"); from g25_lib import *
E = {"dev-libs/a-1": {"RDEPEND": "dev-libs/b"}, "dev-libs/b-1": {}, "dev-libs/o-1": {}, "dev-libs/s-1": {}, "sys-apps/portage-1": {},
     "dev-libs/x-1": {"RDEPEND": "dev-libs/y", "PDEPEND": ""}, "dev-libs/y-1": {"PDEPEND": "dev-libs/x"}}
def drop_b(root):
    shutil.rmtree(root + "/var/db/pkg/dev-libs/b-1")
def w(*l):
    def set_world(root):
        open(root + "/var/lib/portage/world", "w").write("".join(x + "\n" for x in l))
    return set_world
S = ["/var/lib/portage/world"]
ins = [["=dev-libs/a-1", "dev-libs/o", "dev-libs/s", "dev-libs/x", "sys-apps/portage", "--color=n", "--quiet"]]
import merge as m
_i = m.Side.__init__
def side(self, *a):
    _i(self, *a); m._write(self.repo + "/profiles/p/packages", "*dev-libs/s")
m.Side.__init__ = side
merge_case("cycle+system", ins + [w("dev-libs/a"),
  ["--depclean", "--pretend", "--verbose", "dev-libs/y", "--color=n"],
  ["--depclean", "--pretend", "--verbose", "dev-libs/x", "dev-libs/s", "--color=n"],
  ["--depclean", "--pretend", "--color=n"],
  ["--depclean", "--pretend", "@selected", "--color=n"],
  ["--depclean", "--pretend", "=dev-libs/o-1", "--color=n"],
  ["--prune", "--pretend", "dev-libs/o", "--color=n"],
  ["--unmerge", "--pretend", "dev-libs/s", "--color=n"],
  ["--unmerge", "--pretend", "sys-apps/portage", "--color=n"],
  ["--unmerge", "--pretend", "dev-libs/nothing", "--color=n"],
  ["--unmerge", "--pretend", "=dev-libs/o-1", "dev-libs/b", "--color=n"],
  ["--unmerge", "--color=n"],
  ["--depclean", "--pretend", "--exclude", "dev-libs/o", "--color=n"],
], E, show=S)
merge_case("unresolved", ins + [w("dev-libs/a"), drop_b,
  ["--depclean", "--pretend", "--color=n"],
  ["--depclean", "--pretend", "dev-libs/o", "--color=n"],
  ["--prune", "--pretend", "--color=n"],
  ["--depclean", "--color=n"],
], E, show=S)
