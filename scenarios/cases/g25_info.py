import sys; sys.path.insert(0, "scenarios/cases"); from g25_lib import *
E = {"dev-libs/a-1": {"IUSE": "foo bar", "BODY": 'pkg_info() { einfo "pkg_info of ${PF} use=${USE}"; }'}, "dev-libs/a-2": {"IUSE": "foo bar"},
     "dev-libs/o-1": {"SLOT": "0"}}
merge_case("info", [["=dev-libs/a-1", "--color=n", "--quiet"],
  ["--info", "dev-libs/a", "--color=n"],
  ["--info", "--verbose", "--color=n"],
  ["--info", "dev-libs/o", "--color=n"],
  ["--info", "dev-libs/nothing", "--color=n"],
  ["--info", "=dev-libs/a-2", "--color=n"],
  ["--sync", "--color=n"],
  ["--moo", "--color=n"],
], E, make_conf='USE="foo"\nCFLAGS="-O2 -pipe"\nMAKEOPTS="-j3"\nEMERGE_DEFAULT_OPTS="--jobs 2"\n', config={"package.use": "dev-libs/a bar\n", "repos.conf": ""})
