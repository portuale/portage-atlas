import sys; from g23_lib import *
def eb(body): return {"BODY": 'S="${WORKDIR}"\n' + body}
INST = 'src_install() { insinto /usr/s; echo x >x; doins x; insinto /etc; echo c >c; doins c; %s }'
B = ["--color=n"]
which = sys.argv[1:] or ["upgrade", "phases"]
if "upgrade" in which:
    # control run: the same upgrade with `return 0` in place of `exit 0`
    for how in ("return 0", "exit 0"):
        merge_case("upgrade, %s in src_compile" % how, [["=dev-libs/a-1", *B], ["=dev-libs/a-2", *B]],
            {"dev-libs/a-1": eb(INST % ""), "dev-libs/a-2": eb("src_compile() { %s; }\n" % how + INST % "")},
            show=["/usr/s/x", "/etc/c"])
if "phases" in which:
    for ph in ("pkg_pretend", "pkg_setup", "src_unpack", "src_install", "pkg_preinst", "pkg_postinst", "pkg_prerm", "pkg_postrm"):
        body = INST % ("exit 0; " if ph == "src_install" else "")
        if ph != "src_install":
            body += "\n%s() { exit 0; }" % ph
        steps = [["=dev-libs/a-1", *B]]
        if ph in ("pkg_prerm", "pkg_postrm"):
            steps.append(["--unmerge", "dev-libs/a", *B])
        merge_case("exit 0 in " + ph, steps, {"dev-libs/a-1": eb(body)}, show=["/usr/s/x"])
