import sys
from g16_lib import *
# diamond: top has parents b and c, both have parent d. b turns d's flag off.
D = "var/g16prof/"
def prof(order):
    return {D+"d/make.defaults": 'USE="foo"\nACCEPT_KEYWORDS="x86"\nARCH="x86"\nZED="from-d"',
            D+"b/parent": "../d", D+"b/make.defaults": 'USE="-foo"\nZED="from-b"',
            D+"c/parent": "../d", D+"c/make.defaults": 'USE="bar"',
            D+"top/parent": order}
eb = {"dev-libs/a-1": {"EAPI": "8", "IUSE": "foo bar"}}
import shutil
for order in ("../b\n../c",):
    p = setup(files=prof(order), ebuilds=eb)
    l = os.path.join(p.eroot, "etc/portage/make.profile")
    os.unlink(l); os.symlink(os.path.join(p.eroot, D+"top"), l); p.reload_config()
    print("portage profiles", [x[len(p.eroot):] for x in p.settings.profiles])
    envvars(p, ["USE", "ZED"])
    pretend(p, ["dev-libs/a"])
    p.cleanup()
# empty parent file, and a parent that does not exist
for name, txt in (("empty", ""), ("missing", "../nope"), ("comment-only", "# x")):
    print("#####", name)
    p = setup(files={"@P/parent": txt}, ebuilds=eb)
    envvars(p, ["ARCH", "ACCEPT_KEYWORDS"])
    pretend(p, ["dev-libs/a"])
    p.cleanup()
# unsupported profile eapi and unreadable syntax
print("##### eapi 99")
p = setup(files={"@P/eapi": "99"}, ebuilds=eb); pretend(p, ["dev-libs/a"]); p.cleanup()
for label, txt in (("control: plain parent", ".."), ("parent with trailing comment", "..  # comment")):
    print("#####", label)
    p = setup(files={"@P/parent": txt}, ebuilds=eb)
    pretend(p, ["dev-libs/a"])
    p.cleanup()
