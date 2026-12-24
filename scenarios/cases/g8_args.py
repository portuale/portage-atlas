import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
e = lambda **k: dict({"EAPI": "8"}, **k)
case(ebuilds={"dev-libs/a-1": e(), "dev-libs/binonly-1": e()},
      installed={"dev-libs/orphan-1": e(), "dev-libs/a-1": e(), "dev-libs/iu-1": e()},
      binpkgs={"dev-libs/bin-1": e()},
      runs=[(["{PKGDIR}/dev-libs/bin-1.tbz2"], {}),
            (["{PKGDIR}/dev-libs/bin/bin-1-1.xpak"], {}),
            (["{REPO}/dev-libs/a/a-1.ebuild"], {}),
            (["bin"], {"--usepkg": True}),
            (["dev-libs/bin"], {"--usepkg": True}),
            (["orphan"], {"--update": True}),
            (["dev-libs/orphan"], {"--update": True}),
            (["system"], {}),
            (["world"], {}),
            (["dev-libs/a[x?]"], {}),
            ])
