import sys, time; from g21_remote_lib import *
E = {"dev-libs/a-1": A("1", IUSE="foo bar", body_extra="pkg_postinst() { use foo && echo WITHFOO > \"${EROOT}/foo\"; use bar && echo WITHBAR > \"${EROOT}/bar\"; true; }")}
def nap(root): time.sleep(1.1)
def copy_to(sub):
    def publish_sub(root): publish(root, sub)
    return publish_sub
def use(v):
    def set_use(root): open(d(root) + "/conf/etc/portage/package.use", "w").write("dev-libs/a " + v + "\n")
    return set_use
def vdbuse(root):
    for f in glob.glob(root + "/var/db/pkg/dev-libs/a-1/USE"): print("  ", side(root), "installed USE:", open(f).read().strip())
# two binhosts, same cpv and BUILD_ID 1, different builds: "old" built first with USE=bar, "new" later with USE=foo
for label, oprio, nprio in (("new-has-higher-priority", 1, 10), ("old-has-higher-priority", 10, 1)):
    merge_case(label, [use("bar"), B(), copy_to("old"), nap, use("foo"), B(), copy_to("new"),
        binrepos(("o", "old", "verify-signature = false\npriority = %d" % oprio), ("n", "new", "verify-signature = false\npriority = %d" % nprio)),
        ["-G", "-v", "--color=n", "--binpkg-respect-use=n", "dev-libs/a"], dl, vdbuse], E)
# local older build, remote newer build, both BUILD_ID 1
merge_case("local-old-remote-new", [use("bar"), B(), copy_to("old"), nap, use("foo"), B(), copy_to("binhost"),
    lambda root: shutil.copytree(d(root) + "/old", pk(root), dirs_exist_ok=True), binrepos(NS()),
    ["-g", "-K", "-v", "--color=n", "--binpkg-respect-use=n", "dev-libs/a"], dl, vdbuse], E)
