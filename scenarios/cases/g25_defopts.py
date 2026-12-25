import sys; sys.path.insert(0, "scenarios/cases"); from g25_lib import *
E = {"dev-libs/a-1": {}, "dev-libs/b-1": {}}
for opts in ("--keep-going y", "--jobs y", "--quiet-build y --keep-going=y", "--exclude 'dev-libs/b dev-libs/c'", "--jobs 4 --keep-going --with-bdeps y", "--autounmask-write=y", "--select n", "--alert"):
    merge_case("defaults " + opts, [["=dev-libs/a-1", "--color=n"]], E, make_conf=f'EMERGE_DEFAULT_OPTS="{opts}"\n')
