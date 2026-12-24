"""Helpers for group 22: a 127.0.0.1 file server, Manifest writing and DISTDIR listing."""
import hashlib, http.server, os, sys, threading

sys.path.insert(0, "scenarios")
from merge import *
import merge

FILES, LOG, CUT, NORANGE = {}, [], {}, set()


class _H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        rng = self.headers.get("Range")
        LOG.append(self.path + (f" [{rng}]" if rng else ""))
        data = FILES.get(self.path)
        if data is None or (rng and self.path in NORANGE):
            self.send_error(404)
            return
        start = int(rng.split("=")[1].split("-")[0]) if rng else 0
        if start >= len(data) and rng:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{len(data)}")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_response(206 if rng else 200)
        body = data[start:]
        if rng:
            self.send_header("Content-Range", f"bytes {start}-{len(data) - 1}/{len(data)}")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body[:CUT.get(self.path, len(body))])
        self.close_connection = True


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}"


def dist_line(name, data, hashes=("BLAKE2B", "SHA512")):
    f = {"BLAKE2B": hashlib.blake2b, "SHA512": hashlib.sha512, "SHA256": hashlib.sha256}
    return f"DIST {name} {len(data)} " + " ".join(f"{h} {f[h](data).hexdigest()}" for h in hashes)


def side(root):
    return os.path.dirname(root)


def manifest(pkg, *lines):
    def write_manifest(root):
        with open(f"{side(root)}/repo/{pkg}/Manifest", "w") as f:
            f.write("".join(l + "\n" for l in lines))
    return write_manifest


def put(name, data, mode=None):
    def put_distfile(root):
        p = f"{side(root)}/distdir/{name}"
        with open(p, "wb") as f:
            f.write(data)
    return put_distfile


def ls(root):
    d = side(root) + "/distdir"
    for n in sorted(os.listdir(d)):
        p = d + "/" + n
        if os.path.isfile(p):
            b = open(p, "rb").read()
            print(f"  distdir {n} len={len(b)} sha={hashlib.sha1(b).hexdigest()[:8]}")
        else:
            print(f"  distdir {n} (dir)")


def reqs(root):
    print("  requests:", LOG)
    LOG.clear()


def simple(src="${URL}/a.bin", extra="", install='insinto /usr/share/a; doins "${DISTDIR}"/*.bin'):
    return {"SRC_URI": src, "BODY": extra + '\nS="${WORKDIR}"\nsrc_unpack() { :; }\nsrc_install() { ' + install + "; }\n"}


# Copy of merge.Side.run with a chosen extra environment (EXTRA), evaluated per side.
# DISTDIR also in the environment: emerge of Portuale ignores the make.conf one (g22_distdir).
EXTRA = {"DISTDIR": "@/distdir"}
_run = subprocess.run


def _with_env(cmd, **kw):
    if cmd[:2] == ["unshare", "-rm"]:
        d = os.path.dirname(kw["env"]["ROOT"])
        kw["env"] = {**kw["env"], **{k: v.replace("@", d) for k, v in EXTRA.items()}}
    return _run(cmd, **kw)


merge.subprocess.run = _with_env


def cache_ls(root):
    print("  (make.conf DISTDIR listing)")
    ls(root)
