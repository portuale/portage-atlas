import sys, os; from g18_lib import *
def no_ebuild(root): os.unlink(root + "/var/db/pkg/dev-libs/a-1/a-1.ebuild")
# control: the second install runs no removal hook, so nothing should be reported
merge_case("elog-stale-nohook", [I("=dev-libs/a-1"), I("-C", "dev-libs/a"), I("=dev-libs/a-1"), no_ebuild, I("-C", "dev-libs/a")],
  {"dev-libs/a-1": p('pkg_prerm() { ewarn msg-from-first-time; }')})
# same with the logs of the first removal left out: a fresh ROOT that never ran a hook
merge_case("elog-stale-control", [I("=dev-libs/a-1"), no_ebuild, I("-C", "dev-libs/a")],
  {"dev-libs/a-1": p('pkg_prerm() { ewarn msg-from-first-time; }')})
def hl(root): os.link(root + "/usr/share/a/f", root + "/keep")
merge_case("plain-hardlink", [I("=dev-libs/a-1"), hl, I("-C", "dev-libs/a")], {"dev-libs/a-1": p()}, show=["/keep"])
