import sys; from g23_lib import *
def hv(eapi):
    old = eapi == "5"
    pairs = [("", "dev-libs/dep")]
    if not old:
        pairs += [("-b", "dev-libs/dep"), ("-d", "dev-libs/dep"), ("-r", "dev-libs/dep"), ("", "=dev-libs/dep-9999"), ("-b", "dev-libs/nothere")]
    else:
        pairs += [("--host-root", "dev-libs/dep"), ("", "dev-libs/nothere")]
    lines = "\n".join(' has_version %s "%s"; echo "@@ $1 hv %s %s rc=$?"; echo "@@ $1 best %s %s [$(best_version %s "%s")]"' % (f, a, f, a, f, a, f, a) for f, a in pairs)
    lines += '\n has_version "dev-libs/dep[foo]"; echo "@@ $1 hv [foo] rc=$?"\n has_version "dev-libs/dep:0="; echo "@@ $1 hv slot= rc=$?"\n has_version "dev-libs/a"; echo "@@ $1 hv self rc=$? $(best_version dev-libs/a)"'
    return {"EAPI": eapi, "BODY": 'S="${WORKDIR}"\nq() {\n%s\n}\npkg_setup() { q setup; }\nsrc_install() { q install; }\npkg_postinst() { q postinst; }\npkg_prerm() { q prerm; }\npkg_postrm() { q postrm; }\n' % lines}
B = ["--color=n", "--quiet-build=n"]
for eapi in ("5", "7", "8"):
    merge_case("has_version EAPI " + eapi, [["=dev-libs/dep-1", *B], ["=dev-libs/a-1", *B], ["=dev-libs/a-2", *B], ["--unmerge", "dev-libs/a", *B]],
        {"dev-libs/dep-1": {"IUSE": "+foo"}, "dev-libs/a-1": hv(eapi), "dev-libs/a-2": hv(eapi)})
merge_case("has_version invalid atom", [["=dev-libs/a-1", *B]], {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\nsrc_install() { has_version "not an atom"; echo "@@ rc=$?"; has_version "dev-libs/x[bad"; echo "@@ rc=$?"; }'}})
merge_case("has_version -r in EAPI 5", [["=dev-libs/a-1", *B]], {"dev-libs/a-1": {"EAPI": "5", "BODY": 'S="${WORKDIR}"\nsrc_install() { has_version -r dev-libs/x; echo "@@ rc=$?"; }'}})
