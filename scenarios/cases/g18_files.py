import sys, os; sys.path.insert(0, "scenarios"); from merge import *
I = lambda *a: [*a, "--color=n"]
def p(body): return {"BODY": 'S="${WORKDIR}"\n' + body}
def inst(cmds): return p("src_install() {\n" + cmds + "\n}")

def hl(root): os.link(root + "/usr/bin/s", root + "/keep-hardlink")
merge_case("suid-hardlink", [I("=dev-libs/a-1"), hl, I("-C", "dev-libs/a")],
  {"dev-libs/a-1": inst('echo x > s; dobin s; fperms 4755 /usr/bin/s')}, show=["/keep-hardlink"])

def mod(root):
    for f in ("same_mtime", "touched", "conf_mod", "conf_touch", "unprot_mod"):
        d = root + ("/etc/" if f.startswith("conf") else "/usr/share/a/")
        path = d + f
        st = os.stat(path)
        if f in ("same_mtime", "unprot_mod", "conf_mod"):
            open(path, "w").write("changed\n")
        if f in ("same_mtime",): os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
        else: os.utime(path, (1000, 1000))
    l = root + "/usr/share/a/link"; os.unlink(l); os.symlink("elsewhere", l)
merge_case("modified", [I("=dev-libs/a-1"), mod, I("-C", "dev-libs/a")],
  {"dev-libs/a-1": inst('insinto /usr/share/a; for f in same_mtime touched unprot_mod plain; do echo $f > $f; doins $f; done; dosym plain /usr/share/a/link; insinto /etc; for f in conf_mod conf_touch conf_plain; do echo $f > $f; doins $f; done')})

# A directory the admin moved away and replaced with a symlink.
def mv(root):
    os.rename(root + "/usr/share/a", root + "/usr/share/a.real"); os.symlink("a.real", root + "/usr/share/a")
merge_case("dir-to-symlink", [I("=dev-libs/a-1"), mv, I("-C", "dev-libs/a")],
  {"dev-libs/a-1": inst('insinto /usr/share/a/sub; echo x > f; doins f')})

# merged-lib layout: lib -> lib64 made by hand, two packages use both spellings
def pre(root):
    os.makedirs(root + "/usr/lib64"); os.symlink("lib64", root + "/usr/lib")
merge_case("merged-lib", [pre, I("=dev-libs/a-1", "=dev-libs/b-1"), I("-C", "dev-libs/a"), I("-C", "dev-libs/b")],
  {"dev-libs/a-1": inst('insinto /usr/lib/p; echo a > fa; doins fa; echo s > same; doins same'),
   "dev-libs/b-1": inst('insinto /usr/lib64/p; echo b > fb; doins fb')})

# symlink-to-directory owned by one package, files installed through it by another
ebs = {"dev-libs/a-1": inst('keepdir /usr/share/real; dosym real /usr/share/alias'),
       "dev-libs/b-1": inst('insinto /usr/share/alias; echo b > fb; doins fb')}
merge_case("protected-symlink", [I("=dev-libs/a-1"), I("=dev-libs/b-1"), I("-C", "dev-libs/a"), I("-C", "dev-libs/b")], ebs)
merge_case("protected-symlink-ignore", [I("=dev-libs/a-1"), I("=dev-libs/b-1"), I("-C", "dev-libs/a")], ebs,
  make_conf='UNINSTALL_IGNORE="/usr/share/alias"\n')

merge_case("slot-shared", [I("=dev-libs/a-1", "=dev-libs/a-2"), I("-C", "dev-libs/a:2"), I("-C", "dev-libs/a")],
  {"dev-libs/a-1": {"SLOT": "1", **inst('insinto /usr/share/a; echo s > shared; doins shared; echo 1 > one; doins one')},
   "dev-libs/a-2": {"SLOT": "2", **inst('insinto /usr/share/a; echo s > shared; doins shared; echo 2 > two; doins two')}},
  make_conf='FEATURES="${FEATURES} -collision-protect -protect-owned"\n')

merge_case("info-envd", [I("=dev-libs/a-1", "=dev-libs/b-1"), I("-C", "dev-libs/a")],
  {"dev-libs/a-1": inst('printf "LDPATH=/opt/a/lib\\nAVAR=1\\n" > 50a; insinto /etc/env.d; doins 50a; insinto /usr/share/info; printf "INFO-DIR-SECTION Misc\\nSTART-INFO-DIR-ENTRY\\n* a: (a).  A.\\nEND-INFO-DIR-ENTRY\\n" > a.info; doins a.info'),
   "dev-libs/b-1": inst('insinto /usr/share/b; echo b > b; doins b')}, show=["/etc/profile.env","/etc/ld.so.conf"])
