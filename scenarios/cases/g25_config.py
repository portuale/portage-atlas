import sys; sys.path.insert(0, "scenarios/cases"); from g25_lib import *
E = {"dev-libs/cf-1": {"BODY": 'pkg_config() { echo ran >> "${EROOT}/configured"; }'}}
merge_case("config options", [["=dev-libs/cf-1", "--color=n", "--quiet"],
  ["--config", "--pretend", "dev-libs/cf", "--color=n"],
  answer("n\n"), ["--config", "--ask", "dev-libs/cf", "--color=n"],
], E, show=["/configured"])
