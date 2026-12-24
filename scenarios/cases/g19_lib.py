"""Helpers for group 19: tiny real shared libraries and consumers."""
import os, sys
sys.path.insert(0, "scenarios")
from merge import *

def lib(soname, ver, name="foo", libdir="/usr/lib", extra="", dev=True, rdep="", slot="0", links=True):
    body = f'''S="${{WORKDIR}}"
src_compile() {{
  echo 'int {name}(void){{return {ver[0]};}} {extra}' > l.c
  gcc -shared -fPIC -Wl,-soname,lib{name}.so.{soname} -o lib{name}.so.{ver} l.c || die
}}
src_install() {{
  insinto {libdir}; insopts -m0755; doins lib{name}.so.{ver}
'''
    if ver != soname:
        body += f'  dosym lib{name}.so.{ver} {libdir}/lib{name}.so.{soname}\n'
    if dev and links:
        body += f'  dosym lib{name}.so.{soname} {libdir}/lib{name}.so\n'
    body += "}"
    return {"BODY": body, "SLOT": slot, "RDEPEND": rdep}

def app(soname, name="foo", dep="dev-libs/lib", libdir="/usr/lib", bin="use"):
    body = f'''S="${{WORKDIR}}"
src_compile() {{
  echo 'int {name}(void){{return 0;}}' > s.c
  gcc -shared -fPIC -Wl,-soname,lib{name}.so.{soname} -o lib{name}.so.{soname} s.c || die
  echo 'int {name}(void); int main(void){{return {name}();}}' > m.c
  gcc -o {bin} m.c ./lib{name}.so.{soname} || die
}}
src_install() {{ dobin {bin}; }}'''
    return {"BODY": body, "RDEPEND": dep }

REG = "/var/lib/portage/preserved_libs_registry"
