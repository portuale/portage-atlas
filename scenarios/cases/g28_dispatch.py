import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g28_lib import *

def pending(path, cur, new, mode=None):
    d, n = os.path.split(path)
    w = writes({path: cur, f"{d}/._cfg0000_{n}": new})
    def edit(root):
        w(root)
        if mode:
            os.chmod(root + d, mode)
    edit.__name__ = w.__name__
    return edit

D = ["BIN", "dispatch-conf"]
AUTO = [D, "emerge"]
W = dconf()
MC = 'CONFIG_PROTECT="/usr/share/conf"\n'
merge_case("make.conf CONFIG_PROTECT dir", [W, pending("/usr/share/conf/a", "same\n", "same\n"), D], {}, make_conf=MC)
merge_case("control: same file under /etc", [W, pending("/etc/a", "same\n", "same\n"), D], {}, make_conf=MC)
merge_case("make.conf CONFIG_PROTECT_MASK", [W, pending("/etc/masked/m", "one=1\n", "one=2\n"), D], {},
           make_conf='CONFIG_PROTECT_MASK="/etc/masked"\n')
merge_case("no pending updates, exit status", [W, D], {})
merge_case("file argument", [W, pending("/etc/a", "same\n", "same\n"), [*D, "/etc/a"]], {})

def hook(root):
    p = os.path.dirname(root) + "/conf/etc/portage/conf-update.d"
    os.makedirs(p, exist_ok=True)
    with open(p + "/log", "w") as f:
        f.write('#!/bin/sh\ncase "$1" in *-session) echo "hook $1";; *) echo "$*" >> "' + root + '/hooklog";; esac\n')
    os.chmod(p + "/log", 0o755)
CM = dconf(replace_wscomments="yes")
merge_case("conf-update.d hooks on replace", [CM, hook, pending("/etc/a", "# a\nb\n", "# z\nb\n"), D], {}, show=["/hooklog", "/etc/a"])

def modes(root):
    base = root + "/etc/config-archive"
    a = base + (root if "merge-portage-" in root else "") + "/etc/private/key"
    who = "portage" if "merge-portage-" in root else "portuale"
    d, searchable = os.path.dirname(a), []
    while True:
        searchable.append(bool(os.stat(d).st_mode & 1))
        if d == base:
            break
        d = os.path.dirname(d)
    print("  ", who, "archive-dir mode", oct(os.stat(base).st_mode & 0o7777), "| archived key", oct(os.stat(a).st_mode & 0o7777),
          "| reachable by others:", all(searchable))
merge_case("archive of a 0700 config directory", [CM, pending("/etc/private/key", "# a\nsecret=1\n", "# z\nsecret=1\n", 0o700), D, modes], {})

merge_case("replace-wscomments=yes, indentation-only change", [dconf(replace_wscomments="yes"),
           pending("/etc/y.yaml", "a:\n  b: 1\n  c: 2\n", "a:\n  b: 1\nc: 2\n"), D], {}, show=["/etc/y.yaml", "/etc/._cfg0000_y.yaml"])
merge_case("control: replace-wscomments=yes, comment change", [dconf(replace_wscomments="yes"),
           pending("/etc/y.yaml", "# a\nb: 1\n", "# z\nb: 1\n"), D], {}, show=["/etc/y.yaml", "/etc/._cfg0000_y.yaml"])
merge_case("backup names and hidden dir", [W, writes({"/etc/a": "1\n", "/etc/._cfg0000_a~": "1\n", "/etc/b.bak": "1\n",
           "/etc/._cfg0000_b.bak": "1\n", "/etc/.h/c": "1\n", "/etc/.h/._cfg0000_c": "1\n"}), D], {},
           show=["/etc/._cfg0000_a~", "/etc/._cfg0000_b.bak", "/etc/.h/._cfg0000_c"])
merge_case("etc-update, make.conf CONFIG_PROTECT dir", [pending("/usr/share/conf/a", "same\n", "same\n"), ["BIN", "etc-update"]], {}, make_conf=MC)
