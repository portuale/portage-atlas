# merge bed plus PORTAGE_TMPDIR in the calling environment (both sides), so portuale's
# `emerge -C` does not use the host's /var/tmp/portage.
import sys, subprocess; sys.path.insert(0, "scenarios"); from merge import *
import merge
_run = subprocess.run
def run(cmd, *a, **k):
    env = k.get("env")
    if env and "HOME" in env: env["PORTAGE_TMPDIR"] = env["TMPDIR"]
    return _run(cmd, *a, **k)
merge.subprocess.run = run
def p(body="", name="a", **kw):
    return {"BODY": 'S="${WORKDIR}"\nsrc_install() { insinto /usr/share/' + name + '; echo x > f; doins f; }\n' + body, **kw}
I = lambda *a: [*a, "--color=n"]
_content = merge.Side._content
def content(self, rel, path):
    try: return _content(self, rel, path)
    except PermissionError: return "unreadable"
merge.Side._content = content
# "%D" in an argument becomes the side's own directory
_siderun = merge.Side.run
merge.Side.run = lambda self, argv: _siderun(self, [a.replace("%D", self.dir) for a in argv])
