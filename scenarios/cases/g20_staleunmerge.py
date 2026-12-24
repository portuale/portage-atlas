import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "g20_staleenv.py")).read().split("R = ")[0].split("from g20_lib import *")[1])
R = "dev-libs/g20se/g20se-1.ebuild"
conf = 'PORTAGE_TMPDIR="/var/tmp"\n'
E = {"dev-libs/g20se-1": pkg(body=ebuild("OLD"))}
merge_case("failed rebuild, then unmerge (default PORTAGE_TMPDIR)", [["=dev-libs/g20se-1", C], rewrite(R, "BROKEN", "die no;"),
    ["=dev-libs/g20se-1", C], ["--unmerge", "dev-libs/g20se", C], cat("/log")], E, make_conf=conf)
merge_case("control: unmerge only", [["=dev-libs/g20se-1", C], ["--unmerge", "dev-libs/g20se", C], cat("/log")], E, make_conf=conf)
