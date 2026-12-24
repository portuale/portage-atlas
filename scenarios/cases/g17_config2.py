import sys; sys.path.insert(0, "scenarios")
from merge import *
import os, glob
def inst(v): return {"BODY": 'S="${WORKDIR}"\nsrc_install() { dodir /etc; echo %s > "${ED}/etc/a.conf"; }' % v}
EB = {"dev-libs/a-1": inst("one"), "dev-libs/a-2": inst("two")}
def rm(root):
    for p in glob.glob(root + "/etc/._cfg*") + [root + "/etc/a.conf"]:
        if os.path.exists(p): os.unlink(p)
def mine(root): open(root + "/etc/a.conf", "w").write("user\n")
A = ["=dev-libs/a-1", "--color=n"]; B = ["=dev-libs/a-2", "--color=n"]
merge_case("deleted config, rejected update, user recreates it, remerge", [A, lambda r: os.unlink(r+"/etc/a.conf"), B, rm, mine, B], EB,
           show=["/etc/a.conf", "/etc/._cfg0000_a.conf"])
