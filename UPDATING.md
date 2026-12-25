# Updating the databases

Nothing is updated on a schedule. Commits in use are recorded in `SOURCES.md`.

## Portuale (seconds)

Before looking anything up: if the commit in `SOURCES.md` is not the one you are
working on, rebuild and update `SOURCES.md`.

    .venv/bin/python -m atlas.portuale ../portuale HEAD

It reads a commit, so uncommitted changes are left out. The scenarios do not use
the databases: they run the binary they are given.

## Portage (rare: a release, or a change that matters)

Done from this repository. The cards are written by a model and cost tokens:
tell the owner before step 5.

1. Fetch into the bare clone (a bare clone has no fetch refspec):
   `git -C .cache/portage.git fetch origin '+refs/heads/*:refs/heads/*' --tags`
2. Set `COMMIT` in `atlas/build.py`. `run.py` and `merge.py` take the pinned
   source from it (`.cache/src-<commit>/`); `run.py` puts it on `PYTHONPATH` for
   the cases. A case run by hand needs that path set to the new commit.
3. `.venv/bin/python -m atlas.build`, then `atlas.check` and `atlas.trace_check`
   (arguments in `README.md`). A new EAPI may need work in `atlas/eapi.py`.
4. `.venv/bin/python -m atlas.cards import`: it prints how many cards are stale
   (their function changed). Downloaded bugs survive the rebuild;
   `atlas.bugs` adds new ones.
5. Rewrite stale cards, if wanted: `atlas.cards packets PATH...`, the task in
   `BRIEF.md`, `atlas.cards load MODEL`, `atlas.cards import`.
   **Move the old `work/??.md` and `work/??.json` away first**: packet numbers
   start again at 01 and `load` stores every `work/??.json` it finds, so old
   answers would replace newer cards.
6. Rebuild `portuale.db` (its `portage_ref` pairs point into `atlas.db`).
7. Run `scenarios/run.py`. It checks **Portuale's** side only: a row that reads
   `present` says nothing about the new Portage. Where Portage's behaviour may
   have changed, compare the `portage` side of the case's `CMP_JSON`, or rerun
   the case and read it.
8. Update `SOURCES.md`.

The beds import Portage's internals
(`ResolverPlayground`, `_emerge`): expect cases to need repair after a large jump.
