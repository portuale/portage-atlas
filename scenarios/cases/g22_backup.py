# FEATURES=unmerge-backup when an installed file was removed by hand.
import sys; from g22_lib import *

EB = {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\nsrc_install() { insinto /usr/share/a; echo f > f; doins f; echo g > g; doins g; }'}}


def rm_g(root):
    os.remove(root + "/usr/share/a/g")


def pkgdir(root):
    print("  pkgdir", sorted(f for _, _, fs in os.walk(side(root) + "/pkgdir") for f in fs))


for label, pre in (("control", []), ("file_removed", [rm_g])):
    merge_case("unmerge_backup_" + label, [["=dev-libs/a-1", "--color=n"], *pre, ["--unmerge", "dev-libs/a", "--color=n"], pkgdir],
               EB, make_conf='FEATURES="${FEATURES} unmerge-backup"\nBINPKG_FORMAT="gpkg"\n')
