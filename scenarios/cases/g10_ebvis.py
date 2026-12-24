# --use-ebuild-visibility=y / --useoldpkg-atoms: which binaries without an ebuild are candidates (10.4, 10.8)
import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
pg = dict(binpkgs={"app-misc/foo-3": {}, "app-misc/foo-2": {}, "app-misc/foo-1": {}},
          ebuilds={"app-misc/foo-2": {}, "app-misc/foo-1": {}},
          installed={"app-misc/foo-1": {}}, world=["app-misc/foo"])
u = {"--update": True, "--deep": True}
case([(["@world"], {**u, "--usepkgonly": True, "--use-ebuild-visibility": "y"}),
      (["@world"], {**u, "--usepkgonly": True}),
      (["@world"], {**u, "--usepkg": True}),
      (["@world"], {**u, "--usepkg": True, "--useoldpkg-atoms": ["app-misc/foo"]}),
      (["=app-misc/foo-3"], {"--usepkgonly": True, "--use-ebuild-visibility": "y"})], **pg)
