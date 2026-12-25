import sys; sys.path.insert(0, "scenarios/cases"); from g25_lib import *
E = {"dev-libs/a-1": {}, "dev-libs/c-1": {}, "dev-libs/c-2": {"SLOT": "2", "BODY": 'pkg_config() { einfo configured-two; }'}}
merge_case("depclean answered no", [["=dev-libs/a-1", "--oneshot", "--color=n", "--quiet"],
  answer("n\n"), ["--depclean", "--ask", "--color=n"],
  answer(""), ["--config", "c:2", "--color=n"], ["=dev-libs/c-2", "--color=n", "--quiet"],
  ["--config", "c:2", "--color=n"], ["--config", "dev-libs/c:2", "--color=n"],
], E, show=["/var/db/pkg/dev-libs/a-1/SLOT"])
