import sys; sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0]); from both import *
def eb(curl_dep, slots):
    d = {"sys-apps/systemd-1": {"DEPEND": "cryptsetup? ( sys-fs/cryptsetup ) " + curl_dep, "IUSE": "+cryptsetup", "EAPI": "8"},
         "sys-fs/cryptsetup-1": {"DEPEND": "sys-apps/systemd", "EAPI": "8"},
         "net-misc/curl-1": {"DEPEND": "http2? ( net-libs/nghttp2 )", "IUSE": "+http2", "EAPI": "8", "SLOT": "1"},
         "net-libs/nghttp2-1": {"DEPEND": "sys-apps/systemd", "EAPI": "8"}}
    if slots:
        d["net-misc/curl-2"] = {"EAPI": "8", "SLOT": "2"}
    return d
uc = {"make.conf": ('USE="cryptsetup http2"',)}
print("##### control: single slot")
case(ebuilds=eb("net-misc/curl:1", False), user_config=uc, runs=[(["sys-apps/systemd"], {"--cycle-break": "y"})])
print("##### systemd also depends on curl:2")
case(ebuilds=eb("net-misc/curl:1 net-misc/curl:2", True), user_config=uc, runs=[(["sys-apps/systemd"], {"--cycle-break": "y"})])
print("##### control: the second dependency is another package (same shape, different cp)")
d = eb("net-misc/curl:1 net-misc/other", False)
d["net-misc/other-2"] = {"EAPI": "8"}
case(ebuilds=d, user_config=uc, runs=[(["sys-apps/systemd"], {"--cycle-break": "y"})])
print("##### control: both slots, no cycle at all (USE off)")
case(ebuilds=eb("net-misc/curl:1 net-misc/curl:2", True), runs=[(["sys-apps/systemd"], {"--cycle-break": "y", "--quiet": "n"})],
     user_config={"make.conf": ('USE="-cryptsetup -http2"',)})
print("##### both slots, atom order reversed")
case(ebuilds=eb("net-misc/curl:2 net-misc/curl:1", True), user_config=uc, runs=[(["sys-apps/systemd"], {"--cycle-break": "y"})])
