import sys
sys.path.insert(0, "scenarios"); from merge import *
def m(*a): return ["-1", "--nodeps", *a, "--color=n"]
def info(n, good=True):
    head = f"INFO-DIR-SECTION Test\\nSTART-INFO-DIR-ENTRY\\n* {n}: ({n}).  The {n}.\\nEND-INFO-DIR-ENTRY\\n" if good else "garbage\\n"
    return {"BODY": 'S="${WORKDIR}"\nsrc_install() { mkdir -p "${D}/usr/share/info" "${D}/etc/env.d"; printf \'' + head + f'\' > "${{D}}/usr/share/info/{n}.info"; echo INFOPATH=/usr/share/info > "${{D}}/etc/env.d/50{n}"; docompress -x /usr/share/info; }}'}
E = {"app-misc/a-1": info("aaa"), "app-misc/b-1": info("bbb"), "app-misc/bad-1": info("bad", False)}
merge_case("info", [m("=app-misc/a-1"), m("=app-misc/b-1"), m("=app-misc/bad-1"), ["--unmerge", "app-misc/b", "--color=n"],
    ["--unmerge", "app-misc/a", "app-misc/bad", "--color=n"]], E, show=("/usr/share/info/dir",))
