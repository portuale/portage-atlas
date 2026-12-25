import sys; sys.path.insert(0, "scenarios/cases"); from g25_lib import *
E = {
 "dev-libs/foo-1": {"DESCRIPTION": "The foo library", "HOMEPAGE": "http://a.example http://b.example", "LICENSE": "", "SRC_URI": ""},
 "dev-libs/foo-2": {"DESCRIPTION": "The foo library", "KEYWORDS": "~x86", "IUSE": "a"},
 "dev-libs/bar-1": {"DESCRIPTION": "Helper for frobnicating"},
 "dev-libs/masked-1": {"DESCRIPTION": "masked one"},
 "dev-libs/kw-1": {"DESCRIPTION": "only testing", "KEYWORDS": "~x86"},
 "dev-libs/foobar-1": {"DESCRIPTION": "x", "SLOT": "2"},
 "app-misc/foo-1": {"DESCRIPTION": "other foo"},
 "virtual/foo-1": {"DESCRIPTION": "virt"},
}
cfg = {"package.mask": "dev-libs/masked", "sets/mine": "dev-libs/bar\ndev-libs/foo\n"}
merge_case("search", [
  ["=dev-libs/foo-1", "--color=n", "--quiet"],
  ["--search", "foo", "--color=n"],
  ["--search", "masked", "--color=n"],
  ["--search", "kw", "--color=n"],
  ["--searchdesc", "frobnic", "--color=n"],
  ["--search", "%^foo$", "--color=n"],
  ["--search", "@dev-libs/", "--color=n"],
  ["--search", "dev-libs/fo*", "--color=n"],
  ["--search", "nothinghere", "--color=n"],
  ["--search", "--color=n"],
  ["--search", "foo", "--quiet", "--color=n"],
  ["--search", "foo", "--verbose", "--color=n"],
  ["--search", "fooo", "--color=n"],
  ["--search", "fo", "--fuzzy-search=n", "--color=n"],
  ["--search", "foo", "--search-index=n", "--search-similarity", "100", "--color=n"],
  ["--search", "%(", "--color=n"],
  ["foo", "--pretend", "--color=n"],
  ["fooo", "--pretend", "--color=n"],
  ["foo", "--color=n"],
], E, config=cfg)
