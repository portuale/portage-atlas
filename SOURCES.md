# Source commits

The databases are gitignored, so the commits they were built from are recorded
here. Update this file whenever a database is rebuilt from a new commit.

| Database | Source | Commit | Commit date | Recorded |
|---|---|---|---|---|
| `atlas.db` (and `cards/`) | Portage 3.0.84-9 | `327efffc9900cf441985ad5d432a7639685b44e9` | 2026-12-19 11:22:34 +0100 | 2026-12-23 |
| `portuale.db` | Portuale `backlog/open-1222` | `e29af7f67d3bf4b2741dd20e84af86a2eaa05b15` | 2026-12-25 08:58:19 +0000 | 2026-12-25 |

`portuale.db` also links Portuale functions to the functions of `atlas.db`
(`portage_ref`), so a comparison is valid for this pair of commits.

To see what changed since a recorded commit: `git diff <commit>..<new>` in the
source repository. The Portuale database is rebuilt with
`python -m atlas.portuale [REPO] [REV]`. The Portage commit is set by `COMMIT`
in `atlas/build.py`.
