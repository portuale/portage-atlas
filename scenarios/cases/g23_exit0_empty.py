import sys; from g23_lib import *
I = 'insinto /usr/s; echo x >x; doins x'
B = ["--color=n"]
for how in ("die stop", "exit 0"):
    merge_case("upgrade with %s at the start of src_install" % how, [["=dev-libs/a-1", *B], ["=dev-libs/a-2", *B]],
        {"dev-libs/a-1": {"BODY": 'S="${WORKDIR}"\nsrc_install() { %s; }' % I},
         "dev-libs/a-2": {"BODY": 'S="${WORKDIR}"\nsrc_install() { %s; %s; }' % (how, I)}}, show=["/usr/s/x"])
