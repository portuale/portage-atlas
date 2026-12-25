import sys, os; sys.path.insert(0, "scenarios/cases"); from g25_lib import *
E = {"dev-libs/a-1": {}, "dev-libs/b-1": {}, "dev-libs/c-1": {}}
import merge as m
_i = m.Side.__init__
def side(self, *a):
    _i(self, *a)
    r = self.repo
    m._write(r + "/metadata/news/2020-01-01-x/2020-01-01-x.en.txt", "Title: hello\nAuthor: a <a@b.c>\nContent-Type: text/plain\nPosted: 2020-01-01\nRevision: 1\nNews-Item-Format: 2.0\n\nbody")
    m._write(self.dir + "/repo2/profiles/repo_name", "test")
    m._write(self.dir + "/repo2/metadata/layout.conf", "masters =")
m.Side.__init__ = side
m.FEATURES = m.FEATURES.replace("-news", "news")
cfg = {"sets/s1": "dev-libs/a\ndev-libs/b\n", "sets/s2": "dev-libs/b\ndev-libs/c\n"}
merge_case("news+sets", [["=dev-libs/a-1", "--color=n"],
  ["--pretend", "@s1", "--color=n"],
  ["--pretend", "@s1@s2", "--color=n"],
  ["--pretend", "@s1-@s2", "--color=n"],
  ["--pretend", "@{s1}*@{s2}", "--color=n"],
  ["--pretend", "@nosuch", "--color=n"],
  ["--pretend", "--exclude", "@s1", "dev-libs/a", "dev-libs/c", "--color=n"],
  ["--depclean", "--color=n"],
], E, config=cfg)
