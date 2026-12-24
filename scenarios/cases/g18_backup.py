import sys, os, glob, tarfile, io, subprocess; from g18_lib import *
def edit(root):
    open(root + "/etc/a.conf", "w").write("mine\n"); os.unlink(root + "/usr/share/a/gone")
def show_backup(root):
    d = os.path.dirname(root) + "/pkgdir"
    for base, _, files in os.walk(d):
        for f in files:
            path = os.path.join(base, f); print("  backup file:", path[len(d):])
            if f.endswith(".tar"):
                with tarfile.open(path) as t:
                    for m in t.getmembers():
                        if "image.tar" in m.name:
                            z = m.name.rsplit(".", 1)[1]
                            raw = t.extractfile(m).read()
                            tool = {"zst": "zstd", "bz2": "bzip2", "xz": "xz", "gz": "gzip"}[z]
                            data = subprocess.run([tool, "-dc"], input=raw, capture_output=True).stdout
                            with tarfile.open(fileobj=io.BytesIO(data)) as i:
                                print("  image:", sorted(x.name for x in i.getmembers()))
merge_case("unmerge-backup-contents", [I("=dev-libs/a-1"), edit, I("-C", "dev-libs/a"), show_backup],
  {"dev-libs/a-1": p('src_install() { insinto /usr/share/a; echo x > f; doins f; echo g > gone; doins gone; insinto /etc; echo c > a.conf; doins a.conf; }')},
  make_conf='FEATURES="${FEATURES} unmerge-backup"\nBINPKG_FORMAT="gpkg"\n')
