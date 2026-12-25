import sys; sys.path.insert(0, "scenarios/cases"); from g25_lib import *
E = {"dev-libs/a-1": {"LICENSE": "", "RDEPEND": "dev-libs/b"}, "dev-libs/b-1": {}}
def peek(root):
    import os
    d = os.path.dirname(root)
    print("   repo:", sorted(os.listdir(d + "/repo/metadata")), "cache:", os.path.exists(d + "/repo/metadata/md5-cache"), "profiles:", sorted(os.listdir(d + "/repo/profiles")))
merge_case("pretend actions", [["=dev-libs/a-1", "--color=n", "--quiet"], peek,
  ["--regen", "--pretend", "--color=n"], peek,
  ["--sync", "--pretend", "--color=n"],
  ["--check-news", "--pretend", "--color=n"],
  ["--version", "--color=n"],
  ["--list-sets", "--color=n"],
  ["--info", "--color=n", "dev-libs/a"],
  ["--depclean", "--oneshot", "--buildpkgonly", "--pretend", "--color=n", "--quiet"],
  ["--rage-clean", "--pretend", "dev-libs/b", "--color=n"],
  ["--rage-clean", "dev-libs/b", "--color=n"],
], E, make_conf='PORTAGE_NICENESS="7"\n')
merge_case("sched", [["=dev-libs/p-1", "--color=n"]], {"dev-libs/p-1": {"BODY": 'S="${WORKDIR}"\nsrc_compile() { einfo "NICE=$(nice) IO=$(ionice -p $$) POL=$(chrt -p $$ | head -1 | cut -d: -f2) OOM=$(cat /proc/self/oom_score_adj)"; }'}},
  make_conf='PORTAGE_NICENESS="7"\nPORTAGE_IONICE_COMMAND="ionice -c 3 -p \\${PID}"\nPORTAGE_SCHEDULING_POLICY="batch"\nPORTAGE_OOM_SCORE_ADJ="300"\n')
merge_case("sched-bad", [["=dev-libs/a-1", "--pretend", "--color=n"]], E, make_conf='PORTAGE_NICENESS="abc"\nPORTAGE_IONICE_COMMAND="/nonexistent ${PID}"\nPORTAGE_SCHEDULING_POLICY="bogus"\n')
