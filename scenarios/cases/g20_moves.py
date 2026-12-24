import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
E = {"dev-libs/old-1": pkg(), "dev-libs/new-1": pkg(), "dev-libs/slt-1": pkg(slot="1/7"),
     "dev-libs/usr-1": pkg("dev-libs/old dev-libs/slt:1= !dev-libs/gone"),
     "dev-libs/blk-1": pkg("!dev-libs/old"),
     "dev-libs/gone-1": pkg(), "dev-libs/oth-1": pkg()}
upd = "move dev-libs/old dev-libs/new\nslotmove dev-libs/slt 1 2\nmove dev-libs/gone dev-libs/blk\n"
merge_case("moves", [["--nodeps", "dev-libs/old", "dev-libs/slt", "dev-libs/usr", "dev-libs/blk", "dev-libs/gone", C],
    write("etc/portage/package.use", "# c\ndev-libs/old a\ndev-libs/old::test b\n=dev-libs/old-1 c\n  dev-libs/old:0 d\ndev-libs/slt:1 e\ndev-libs/nothere f\n"),
    write("etc/portage/package.mask", "-dev-libs/old\n>=dev-libs/old-5\n"),
    write("etc/portage/profile/packages", "*dev-libs/old\n"),
    write("etc/portage/sets/mine", "dev-libs/old\ndev-libs/slt:1\n"),
    write("var/lib/portage/world", "dev-libs/old\ndev-libs/slt:1\ndev-libs/usr\n# comment\n\ndev-libs/old::test\n"),
    write("profiles/updates/4Q-2026", upd, repo=True),
    ["dev-libs/oth", C],
    ["--unmerge", "dev-libs/new", C],
   ], E, show=["/var/lib/portage/world", "/var/db/pkg/dev-libs/usr-1/RDEPEND", "/var/db/pkg/dev-libs/blk-1/RDEPEND", "/etc/portage/package.use", "/etc/portage/._cfg0000_package.use"])
