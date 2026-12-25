import sys; sys.path.insert(0, "scenarios/cases"); from g25_lib import *
E = {"dev-libs/p-1": {"BODY": 'S="${WORKDIR}"\nsrc_compile() { einfo "NICE=$(nice) IO=$(ionice -p $$) POL=$(chrt -p $$ | head -1 | cut -d: -f2)"; }'}}
V = {"PORTAGE_NICENESS": "7", "PORTAGE_IONICE_COMMAND": "ionice -c 3 -p ${PID}", "PORTAGE_SCHEDULING_POLICY": "batch"}
merge_case("from make.conf", [["=dev-libs/p-1", "--color=n"]], E,
  make_conf='PORTAGE_NICENESS="7"\nPORTAGE_IONICE_COMMAND="ionice -c 3 -p \\${PID}"\nPORTAGE_SCHEDULING_POLICY="batch"\n')
_p = merge.subprocess.run
merge.subprocess.run = lambda *a, **k: _p(*a, **{**k, "env": {**k["env"], **V}})
merge_case("control: from the environment", [["=dev-libs/p-1", "--color=n"]], E)
