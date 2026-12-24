import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
for label, kw in (("empty KEYWORDS", ""), ("KEYWORDS -*", "-*"), ("only another arch", "mips"), ("control ~x86", "~x86")):
    print("#####", label)
    case(runs=[(["dev-libs/a"], {"--autounmask": True})], ebuilds={"dev-libs/a-1": {"EAPI": "8", "KEYWORDS": kw}})
