import sys, os, glob; from g18_lib import *
def noisy(root): open(root + "/noisy", "w").close()
def quiet(root): os.unlink(root + "/noisy")
def tdirs(root):
    print("  build dirs left in PORTAGE_TMPDIR:", sorted(glob.glob(os.path.dirname(root) + "/tmp/portage/*/*")))
merge_case("elog-stale", [noisy, I("=dev-libs/a-1"), I("-C", "dev-libs/a"), tdirs, quiet, I("=dev-libs/a-1"), I("-C", "dev-libs/a"), tdirs],
  {"dev-libs/a-1": p('pkg_prerm() { [[ -e ${ROOT}/noisy ]] && ewarn msg-from-first-time; :; }')})
def hl(root): os.link(root + "/usr/share/a/f", root + "/keep")
merge_case("plain-hardlink", [I("=dev-libs/a-1"), hl, I("-C", "dev-libs/a")], {"dev-libs/a-1": p()}, show=["/keep"])
def mod(root):
    path = root + "/usr/share/a/f"; st = os.stat(path); os.utime(path, (1000, 1000))
    open(root + "/etc/a.conf", "w").write("mine\n")
merge_case("no-orphans", [I("=dev-libs/a-1"), mod, I("-C", "dev-libs/a")],
  {"dev-libs/a-1": p('src_install() { insinto /usr/share/a; echo x > f; doins f; insinto /etc; echo c > a.conf; doins a.conf; echo d > b.conf; doins b.conf; }')},
  make_conf='FEATURES="${FEATURES} -unmerge-orphans"\n')
# ld.so.conf / profile.env after removing the only env.d provider
merge_case("envd-depclean", [I("=dev-libs/b-1"), I("-1", "=dev-libs/a-1"), I("--depclean")],
  {"dev-libs/a-1": p('src_install() { echo LDPATH=/opt/a/lib > 50a; insinto /etc/env.d; doins 50a; }'), "dev-libs/b-1": p(name="b")}, show=["/etc/ld.so.conf", "/etc/profile.env"])
# empty @world, but a @system member: the control for the empty-world run
