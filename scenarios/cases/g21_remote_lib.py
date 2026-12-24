import sys, os, glob, shutil, threading, functools, http.server; from g21_lib import *
LOG = []
BASE = M._T
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *a):
        LOG.append((self.path, a[1] if len(a) > 1 else "", self.headers.get("If-Modified-Since")))
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=BASE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
def url(root, sub="binhost"): return "http://127.0.0.1:%d/%s/%s" % (srv.server_address[1], os.path.basename(d(root)), sub)

def publish(root, sub="binhost"):
    """move $PKGDIR to a directory the server serves"""
    shutil.rmtree(d(root) + "/" + sub, ignore_errors=True)
    shutil.copytree(pk(root), d(root) + "/" + sub)
    shutil.rmtree(pk(root)); os.makedirs(pk(root))
def binrepos(*sections, scheme="http"):
    """sections: (name, sub, extra lines)"""
    def step(root):
        t = ""
        for name, sub, extra in sections:
            u = url(root, sub) if scheme == "http" else "file://" + d(root) + "/" + sub
            t += "[%s]\nsync-uri = %s\nlocation = %s/dl-%s\n%s\n" % (name, u, d(root), name, extra)
        with open(d(root) + "/conf/etc/portage/binrepos.conf", "w") as f: f.write(t)
    step.__name__ = "binrepos"
    return step
def NS(name="h", sub="binhost", extra="verify-signature = false"): return (name, sub, extra)
def reqs(root):
    print("  ", side(root), "requests", [(p.split("/", 2)[2], c, bool(i)) for p, c, i in LOG if os.path.basename(d(root)) in p])
    LOG[:] = [x for x in LOG if os.path.basename(d(root)) not in x[0]]
def dl(root):
    out = []
    for x in glob.glob(d(root) + "/dl-*"):
        out += [os.path.relpath(os.path.join(b, f), d(root)) for b, _, fs in os.walk(x) for f in fs]
    print("  ", side(root), "downloaded", sorted(out), "pkgdir", sorted(os.path.relpath(os.path.join(b, f), pk(root)) for b, _, fs in os.walk(pk(root)) for f in fs))
B = lambda v="1", *o: ["-B", f"=dev-libs/a-{v}", "--color=n", "-q", *o]
