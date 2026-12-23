"""Compare the EAPI tables of lib/portage/eapi.py and bin/eapi.sh for features both describe."""
import collections
import sqlite3
import sys

from .build import DB

SAME = {"bdepend": "has_BDEPEND", "idepend": "has_IDEPEND", "rdepend_depend": "uses_RDEPEND_as_DEPEND", "broot": "has_BROOT",
        "sysroot": "has_SYSROOT", "prefix": "has_prefix_vars", "pkg_pretend": "has_pkg_pretend", "masked_use": "has_MASKED_USE",
        "src_prepare_src_configure": "has_src_prepare", "exports_PORTDIR": "has_legacy_repo_vars",
        "exports_ECLASSDIR": "has_legacy_repo_vars", "dosed_dohard": "has_dosed"}


def main():
    db = sqlite3.connect(DB)
    t = collections.defaultdict(dict)
    for lang, n, e, v in db.execute("select lang, name, eapi, value from eapi_attr"):
        t[lang, n][e] = v
    bad = 0
    for p, s in SAME.items():
        a, b = t["python", p], t["shell", "___eapi_" + s]
        diff = [f"{e}: python {a[e]} shell {b[e]}" for e in a if e != "None" and a[e] != b[e]]
        real = [d for d in diff if not d.startswith("unsupported")]
        bad += bool(real)
        print(f"{'DIFF' if real else 'ok  '} {p} / {s}", *diff, sep="  ")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
