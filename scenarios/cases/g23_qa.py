import sys; from g23_lib import *
BODY = r'''S="${WORKDIR}"
src_configure() { echo "configure: WARNING: unrecognized options: --disable-zzz"; echo "make[1]: warning: jobserver unavailable: using -j1."; echo "g++: warning: command line option -Wfoo is valid for C but not for C++"; }
src_compile() { echo 'int f(void){return 1;}' > m.c; gcc -shared -fPIC -Wl,-soname,libz9.so.1 m.c -o libz9.so.1.0; }
src_install() { exeinto /usr/lib64; doexe libz9.so.1.0; insinto /usr/s; echo ${D} > leak; doins leak; dodir /var/lib/z; }'''
merge_case("build log QA, soname symlink, world-writable setuid", [["=dev-libs/a-1", "--color=n", "--quiet-build=n"]], {"dev-libs/a-1": {"BODY": BODY}},
    show=["/usr/lib64/libz9.so.1", "/var/lib/z/ww"])
