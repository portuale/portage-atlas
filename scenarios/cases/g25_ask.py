import sys; sys.path.insert(0, "scenarios/cases"); from g25_lib import *
E = {"dev-libs/a-1": {}, "dev-libs/b-1": {}, "dev-libs/c-1": {}, "dev-libs/c-2": {"SLOT": "2"},
     "dev-libs/cf-1": {"BODY": 'pkg_config() { einfo "configuring ${PV} root=${ROOT} mj=${MERGE_TYPE}"; echo done > "${EROOT}/configured"; }'},
     "dev-libs/cf-2": {"SLOT": "2", "BODY": 'pkg_config() { echo two >> "${EROOT}/configured"; }'},
     "dev-libs/bad-1": {"BODY": 'pkg_config() { die nope; }'}, "dev-libs/nc-1": {}}
def world(root):
    open(root + "/var/lib/portage/world", "w").write("dev-libs/a\ndev-libs/b\ndev-libs/c:0\ndev-libs/c:2\ndev-libs/gone\n")
S = ["/var/lib/portage/world", "/configured"]
base = [["=dev-libs/a-1", "=dev-libs/b-1", "=dev-libs/c-1", "=dev-libs/c-2", "--color=n", "--quiet", "--oneshot"], world]
merge_case("deselect", base + [
  ["--deselect", "--pretend", "dev-libs/a", "--color=n"],
  ["--deselect", "--pretend", "=dev-libs/c-2", "--color=n"],
  ["--deselect", "--pretend", "c", "--color=n"],
  ["--deselect", "--pretend", "dev-libs/gone", "--color=n"],
  ["--deselect", "--pretend", "dev-libs/nothing", "--color=n"],
  ["--deselect", "--pretend", "@world", "--color=n"],
  answer("n\n"), ["--deselect", "--ask", "dev-libs/a", "--color=n"],
  answer(""), ["--deselect", "--ask", "dev-libs/a", "--color=n"],
  answer("zz\nyes\n"), ["--deselect", "--ask", "dev-libs/a", "--color=n"],
  answer("\n"), ["--deselect", "--ask", "dev-libs/b", "--color=n"],
  answer("y\n"), ["--unmerge", "--ask", "dev-libs/c:2", "--color=n"],
  answer("n\n"), ["--depclean", "--ask", "--color=n", "--quiet"],
  answer("y\n"), ["--ask", "--ask-enter-invalid", "--unmerge", "dev-libs/a", "--color=n"],
  answer("\ny\n"), ["--ask", "--ask-enter-invalid", "--unmerge", "dev-libs/b", "--color=n"],
], E, show=S)
merge_case("config", [["=dev-libs/cf-1", "=dev-libs/cf-2", "dev-libs/bad", "dev-libs/nc", "--color=n", "--quiet"],
  ["--config", "dev-libs/cf:0", "--color=n"],
  ["--config", "--pretend", "dev-libs/cf", "--color=n"],
  answer("2\ny\n"), ["--config", "--ask", "dev-libs/cf", "--color=n"],
  ["--config", "dev-libs/cf", "--color=n"],
  ["--config", "dev-libs/bad", "--color=n"],
  ["--config", "dev-libs/nc", "--color=n"],
  ["--config", "=dev-libs/cf-1", "--color=n"],
  ["--config", "cf:2", "--color=n"],
  ["--config", "dev-libs/zz", "--color=n"],
  ["--config", "--color=n"],
  ["--config", "dev-libs/cf:0", "dev-libs/nc", "--color=n"],
], E, show=S)
