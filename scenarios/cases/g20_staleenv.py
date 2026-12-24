import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
def ebuild(gen, die=""):
    return f'S="${{WORKDIR}}"\nsrc_install() {{ insinto /x; echo {gen} > f; doins f; {die} }}\n' \
        f'pkg_prerm() {{ echo "prerm of {gen} PV=${{PV}}" >> "${{EROOT}}/log"; }}\npkg_postrm() {{ echo "postrm of {gen}" >> "${{EROOT}}/log"; }}'
def rewrite(rel, gen, die=""):
    return write(rel, 'EAPI="8"\nSLOT="0"\nKEYWORDS="x86"\nDESCRIPTION="x"\n' + ebuild(gen, die) + "\n", repo=True)
R = "dev-libs/g20se/g20se-1.ebuild"
def E(): return {"dev-libs/g20se-1": pkg(body=ebuild("OLD")), "dev-libs/g20se-2": pkg(body=ebuild("V2"))}
merge_case("failed rebuild, then upgrade", [["=dev-libs/g20se-1", C], rewrite(R, "BROKEN", "die no;"),
    ["=dev-libs/g20se-1", C], ["=dev-libs/g20se-2", C], cat("/log")], E())
merge_case("control: upgrade only", [["=dev-libs/g20se-1", C], ["=dev-libs/g20se-2", C], cat("/log")], E())
merge_case("same-version reinstall of a changed ebuild", [["=dev-libs/g20se-1", C], rewrite(R, "NEW"),
    ["=dev-libs/g20se-1", C], cat("/log")], E())
