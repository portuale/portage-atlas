import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
# --newuse, flag newly in IUSE but masked for this package only (package.use.mask)
e = {"dev-libs/a-1": {"EAPI": "8", "IUSE": "foo"}}
i = {"dev-libs/a-1": {"EAPI": "8"}}
for label, prof in (("package.use.mask", {"package.use.mask": ("dev-libs/a foo",)}),
                    ("control: global use.mask", {"use.mask": ("foo",)})):
    print("#####", label)
    case(runs=[(["dev-libs/a"], {"--update": True, "--newuse": True})],
         ebuilds=e, installed=i, world=["dev-libs/a"], profile=prof)
print("##### package.use.mask flag dropped from IUSE")
case(runs=[(["dev-libs/a"], {"--update": True, "--newuse": True})],
     ebuilds={"dev-libs/a-1": {"EAPI": "8"}},
     installed={"dev-libs/a-1": {"EAPI": "8", "IUSE": "foo", "USE": ""}},
     world=["dev-libs/a"], profile={"package.use.mask": ("dev-libs/a foo",)})
