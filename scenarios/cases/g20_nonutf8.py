import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from g20_lib import *
body = '''S="${WORKDIR}"
src_install() { insinto /usr/share/g20u8; echo a > a; doins a; echo b > "${ED}/usr/share/g20u8/$(printf 'caf\\351')"; }'''
merge_case("package with a latin-1 file name", [["dev-libs/g20u8", C], ["dev-libs/g20u8", C], ["--unmerge", "dev-libs/g20u8", C], vdb], {"dev-libs/g20u8-1": pkg(body=body)})
