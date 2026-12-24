import sys, time; from g21_remote_lib import *
E = {"dev-libs/a-1": A("1", IUSE="foo bar"), "dev-libs/a-2": A("2")}
def nap(root): time.sleep(1.1)
def copy_to(sub):
    def publish_sub(root): publish(root, sub)
    return publish_sub
def use(v):
    def set_use(root): open(d(root) + "/conf/etc/portage/package.use", "w").write("dev-libs/a " + v + "\n")
    return set_use
def binhost(root):
    open(d(root) + "/conf/etc/portage/make.conf", "a").write('PORTAGE_BINHOST="%s"\n' % url(root))
def restore_local(root): shutil.copytree(d(root) + "/old", pk(root), dirs_exist_ok=True)
def show(root):
    files(root); index(root)
    for f in sorted(glob.glob(pk(root) + "/**/*.gpkg.tar", recursive=True)):
        import tarfile
        print("     ", os.path.relpath(f, pk(root)), os.path.getsize(f), __import__("hashlib").md5(open(f, "rb").read()).hexdigest()[:8])
G = ["-g", "-K", "-v", "--color=n", "--binpkg-respect-use=n", "dev-libs/a"]
which = sys.argv[1:] or ["plain", "clash", "same"]
if "plain" in which:
    merge_case("PORTAGE_BINHOST download into PKGDIR", [B(), publish, binhost, G, show, lambda root: shutil.rmtree(d(root) + "/binhost"), ["-K", "-p", "--color=n", "dev-libs/a"]], E)
if "clash" in which:
    merge_case("PORTAGE_BINHOST same file name as a local build", [use("bar"), B(), copy_to("old"), nap, use("foo"), B(), copy_to("binhost"), restore_local, binhost, show, G, show], E)
if "same" in which:
    merge_case("local and remote identical instance", [B(), copy_to("binhost"), lambda root: shutil.copytree(d(root) + "/binhost", pk(root), dirs_exist_ok=True), binrepos(NS()), G, reqs, dl], E)

if "after" in which or not sys.argv[1:]:
    # the unsigned file Portuale refused: is it installable from $PKGDIR afterwards?
    merge_case("refused then -K", [B(), publish, binhost, G, lambda root: shutil.rmtree(d(root) + "/binhost"), ["-K", "-q", "--color=n", "dev-libs/a"], ["portageq", "has_version", os.environ.get("X", "/"), "dev-libs/a"]], E)
    # same file name, download directory = $PKGDIR through binrepos.conf: what is left for later offline use
    def br(root):
        open(d(root) + "/conf/etc/portage/binrepos.conf", "w").write("[h]\nsync-uri = %s\nlocation = %s\nverify-signature = false\n" % (url(root), pk(root)))
    merge_case("location=PKGDIR overwrite then local reinstall", [use("bar"), B(), copy_to("old"), nap, use("foo"), B(), copy_to("binhost"), restore_local, br, G, show,
        ["--unmerge", "-q", "--color=n", "dev-libs/a"], lambda root: shutil.rmtree(d(root) + "/binhost"), lambda root: os.unlink(d(root) + "/conf/etc/portage/binrepos.conf"),
        use("bar"), ["-K", "-v", "--color=n", "dev-libs/a"]], E)
