import sys; sys.path.insert(0, "scenarios/cases"); from g26_lib import *
ebuilds = {"dev-libs/b-1": pkg(INST + '\npkg_postinst() { elog "hello from b"; }'),
           "dev-libs/f-1": pkg('src_compile() { einfo compiling; die boom; }')}
steps = [["dev-libs/b", "--color=n"], showlogs, rootlogs, ["dev-libs/f", "--color=n"], showlogs, rootlogs]
merge_case("logdir_empty", steps, ebuilds)
unset_logdir()
merge_case("logdir_unset", steps, ebuilds)
