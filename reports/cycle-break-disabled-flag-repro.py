#!/usr/bin/env python3
"""--cycle-break drops a dependency that turning a USE flag off adds.

Usage: python3 cycle-break-disabled-flag-repro.py /path/to/portage-checkout
Uses ResolverPlayground in a temporary directory; the system is not touched.
"""
import atexit, grp, os, pwd, shutil, subprocess, sys, tempfile
SRC = os.path.abspath(sys.argv[1])
sys.dont_write_bytecode = True
sys.path.insert(0, SRC + "/lib")
os.environ["PORTAGE_USERNAME"] = pwd.getpwuid(os.getuid()).pw_name
os.environ["PORTAGE_GRPNAME"] = grp.getgrgid(os.getgid()).gr_name
import portage
portage._internal_caller = True
portage._disable_legacy_globals()
os.environ["PATH"] = portage.const.PORTAGE_BIN_PATH + ":" + os.environ["PATH"]
gpg = tempfile.mkdtemp(prefix="gpg_")
shutil.copytree(SRC + "/lib/portage/tests/.gnupg", gpg, dirs_exist_ok=True)
os.chmod(gpg, 0o700)
os.environ["PORTAGE_GNUPGHOME"] = gpg
atexit.register(lambda: (subprocess.run(["gpgconf", "--homedir", gpg, "--kill", "all"], capture_output=True), shutil.rmtree(gpg, True)))
from portage.tests.resolver.ResolverPlayground import ResolverPlayground

for name, dep in (
    ("negated dependency ", "harfbuzz? ( media-libs/harfbuzz ) !harfbuzz? ( dev-libs/gnutls )"),
    ("USE dependency     ", "harfbuzz? ( media-libs/harfbuzz ) dev-libs/gnutls[harfbuzz=]"),
    ("control: no negation", "harfbuzz? ( media-libs/harfbuzz )"),
    ("control: unconditional", "harfbuzz? ( media-libs/harfbuzz ) dev-libs/gnutls"),
):
    p = ResolverPlayground(
        ebuilds={
            "media-libs/freetype-1": {"EAPI": "8", "IUSE": "harfbuzz", "DEPEND": dep},
            "media-libs/harfbuzz-1": {"EAPI": "8", "DEPEND": "media-libs/freetype"},
            "dev-libs/gnutls-1": {"EAPI": "8", "IUSE": "harfbuzz"},
        },
        user_config={"make.conf": ('USE="harfbuzz"',)},
    )
    try:
        r = p.run(["media-libs/harfbuzz"], options={"--cycle-break": "y"})
        print(f"{name}: success={r.success} mergelist={r.mergelist}")
    finally:
        p.cleanup()
