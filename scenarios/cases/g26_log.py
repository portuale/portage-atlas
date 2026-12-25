import sys; sys.path.insert(0, "scenarios/cases"); from g26_lib import *
ebuilds = {"dev-libs/a-1": pkg(INST), "dev-libs/a-2": pkg(INST),
           "dev-libs/b-1": pkg(INST + '\npkg_postinst() { elog "hello from b"; ewarn "warn from b"; }')}
merge_case("emerge_log", [["=dev-libs/a-1", "--color=n"], ["=dev-libs/a-2", "dev-libs/b", "--color=n"],
    ["--unmerge", "dev-libs/a", "--color=n"], ["--depclean", "--color=n"], showlogs,
    cat("_log/emerge.log", "_log/portage/elog/summary.log")], ebuilds)
merge_case("emerge_log_logdir", [["=dev-libs/a-1", "dev-libs/b", "--color=n"], showlogs, cat("_log/portage/elog/summary.log", "_log/emerge.log")],
    ebuilds, make_conf='PORTAGE_LOGDIR="/var/log/portage"\nPORTAGE_LOG_FILTER_FILE_CMD=""\n')
