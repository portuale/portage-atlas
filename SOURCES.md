# Source commits

The databases are gitignored, so the commits they were built from are recorded
here. Update this file whenever a database is rebuilt from a new commit.

| Database | Source | Commit | Commit date | Recorded |
|---|---|---|---|---|
| `atlas.db` (and `cards/`) | Portage 3.0.84-9 | `327efffc9900cf441985ad5d432a7639685b44e9` | 2026-12-19 11:22:34 +0100 | 2026-12-23 |
| `portuale.db` | Portuale `backlog/atlas-1225-review` | `310855b10510876a848c9938ef10369b8c51ff5e` | 2026-12-28 13:46:12 +0000 | 2026-12-28 |

`portuale.db` also links Portuale functions to the functions of `atlas.db`
(`portage_ref`), so a comparison is valid for this pair of commits.

To see what changed since a recorded commit: `git diff <commit>..<new>` in the
source repository. The Portuale database is rebuilt with
`python -m atlas.portuale [REPO] [REV]`. The Portage commit is set by `COMMIT`
in `atlas/build.py`.
