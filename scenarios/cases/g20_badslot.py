import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
def badslot(root):
    d = root + "/var/db/pkg/dev-libs/g20bs-1/"
    os.unlink(d + "metadata"); open(d + "SLOT", "w").write("!!\n")
def intact(root):
    pass
E = {"dev-libs/g20bs-1": pkg(slot="2")}
for label, f in [("invalid SLOT in the installed entry", badslot), ("control: intact entry", intact)]:
    merge_case(label, [["dev-libs/g20bs", C], f, ["--oneshot", "dev-libs/g20bs", C], vdb], E)
