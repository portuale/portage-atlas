import sys, os, shutil; sys.path.insert(0, "scenarios"); from merge import *
def p(extra, body=""): return {"BODY": 'S="${WORKDIR}"\nsrc_install() { insinto /usr/share/' + extra + '; echo x > f; doins f; }\n' + body}
for phase in ("pkg_prerm", "pkg_postrm"):
    eb = {"dev-libs/a-1": p("a", phase + '() { ewarn msg-from-' + phase + '; die boom; }')}
    merge_case("die-" + phase, [["=dev-libs/a-1", "--color=n"], ["-C", "dev-libs/a", "--color=n"]], eb)
    merge_case("die-" + phase + "-ebuild-unmerge", [["=dev-libs/a-1", "--color=n"],
        ["ebuild", "@REPO@", "unmerge"]] if False else [["=dev-libs/a-1", "--color=n"], ["portageq", "has_version", os.environ.get("X","/"), "dev-libs/a"]], eb)
    merge_case("die-" + phase + "-depclean", [["-1", "=dev-libs/a-1", "--color=n"], ["--depclean", "--color=n"]], eb,
        config={})

def rm_contents(root): os.unlink(root + "/var/db/pkg/dev-libs/a-1/CONTENTS")
merge_case("no-CONTENTS", [["=dev-libs/a-1", "--color=n"], rm_contents, ["-C", "dev-libs/a", "--color=n"]], {"dev-libs/a-1": p("a")})
def rm_env(root): os.unlink(root + "/var/db/pkg/dev-libs/a-1/environment.bz2")
merge_case("no-env", [["=dev-libs/a-1", "--color=n"], rm_env, ["-C", "dev-libs/a", "--color=n"]],
  {"dev-libs/a-1": p("a", 'pkg_prerm() { echo prerm > "${ROOT}/prerm-ran"; }')})
merge_case("self-portage", [["=sys-apps/portage-1", "--color=n"], ["-C", "sys-apps/portage", "--color=n"]], {"sys-apps/portage-1": p("portage")})
merge_case("self-portage-prune", [["=sys-apps/portage-1", "=sys-apps/portage-2", "--color=n"], ["--prune", "--nodeps", "sys-apps/portage", "--color=n"]],
  {"sys-apps/portage-1": {"SLOT": "1", **p("p1")}, "sys-apps/portage-2": {"SLOT": "2", **p("p2")}})
