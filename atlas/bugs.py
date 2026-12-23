"""Download the bugs the code refers to from bugs.gentoo.org (read only, cached in atlas.db).

    python -m atlas.bugs            summary and status of every referenced bug
    python -m atlas.bugs comments PATH_PREFIX...   also the discussion, for bugs of these files
"""
import json
import sqlite3
import sys
import time
import urllib.error
import urllib.request

from .build import DB

URL = "https://bugs.gentoo.org/rest/bug"


def get(url):
    r = urllib.request.Request(url, headers={"User-Agent": "code-atlas/0.1", "Accept": "application/json"})
    with urllib.request.urlopen(r, timeout=40) as f:
        return json.load(f)


def fetch(ids, db):
    q = ",".join(map(str, ids))
    try:
        d = get(f"{URL}?id={q}&limit=0&include_fields=id,summary,status,resolution,product,component,creation_time")
    except urllib.error.HTTPError as e:
        if len(ids) == 1:
            print(f"bug {ids[0]}: HTTP {e.code}")
            db.execute("insert or replace into bug values(?,?,?,?,?,?,?,?)", (ids[0], None, f"unavailable (HTTP {e.code})", *[None] * 5))
            return
        for i in ids:
            fetch([i], db)
        return
    for b in d["bugs"]:
        db.execute("insert or replace into bug values(?,?,?,?,?,?,?,?)", (b["id"], b["summary"], b["status"], b["resolution"],
                   b["product"], b["component"], b["creation_time"], None))
    for i in set(ids) - {b["id"] for b in d["bugs"]}:
        db.execute("insert or replace into bug values(?,?,?,?,?,?,?,?)", (i, None, "unavailable", *[None] * 5))


def main():
    db = sqlite3.connect(DB)
    want = [r[0] for r in db.execute("select distinct bug from bugref where bug not in (select id from bug) order by 1")]
    for i in range(0, len(want), 100):
        fetch(want[i:i + 100], db)
        db.commit()
        time.sleep(0.5)
    if sys.argv[1:2] == ["comments"]:
        for pre in sys.argv[2:]:
            ids = [r[0] for r in db.execute("select distinct bug from bugref where path like ? and bug not in (select bug from "
                                            "bug_comment) and bug in (select id from bug where summary is not null)", (pre + "%",))]
            for i in range(0, len(ids), 15):
                c = ids[i:i + 15]
                d = get(f"{URL}/{c[0]}/comment?include_fields=id,count,time,text&" + "&".join(f"ids={x}" for x in c[1:]))
                for b, v in d["bugs"].items():
                    db.executemany("insert or replace into bug_comment values(?,?,?,?)",
                                   [(int(b), n, x["time"], x["text"]) for n, x in enumerate(v["comments"])])
                db.commit()
                time.sleep(0.5)
    print(db.execute("select count(*), sum(summary is null) from bug").fetchone(), "bugs, unavailable;",
          db.execute("select count(*), count(distinct bug) from bug_comment").fetchone(), "comments, bugs")


if __name__ == "__main__":
    main()
