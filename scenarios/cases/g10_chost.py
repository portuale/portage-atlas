import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
pg = dict(
    binpkgs={"dev-libs/a-2": {"CHOST": "aarch64-unknown-linux-gnu"}},
    ebuilds={"dev-libs/a-1": {}},
    user_config={"make.conf": ('CHOST="x86_64-pc-linux-gnu"',)},
)
case([(["dev-libs/a"], {"--usepkg": True}), (["dev-libs/a"], {"--usepkgonly": True})], **pg)
print("##### control: same binary, matching CHOST")
pg = dict(
    binpkgs={"dev-libs/a-2": {"CHOST": "x86_64-pc-linux-gnu"}},
    ebuilds={"dev-libs/a-1": {}},
    user_config={"make.conf": ('CHOST="x86_64-pc-linux-gnu"',)},
)
case([(["dev-libs/a"], {"--usepkg": True})], **pg)
