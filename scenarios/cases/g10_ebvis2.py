# --usepkgonly --use-ebuild-visibility=y: a binary whose ebuild exists and is visible
import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
pg = dict(binpkgs={"app-misc/foo-2": {}}, ebuilds={"app-misc/foo-2": {}})
case([(["app-misc/foo"], {"--usepkgonly": True, "--use-ebuild-visibility": "y"}),
      (["=app-misc/foo-2"], {"--usepkg": True, "--use-ebuild-visibility": "y"}),
      (["app-misc/foo"], {"--usepkgonly": True})], **pg)
