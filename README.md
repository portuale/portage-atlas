# portage-atlas

A database of every function of Gentoo Portage, every fork in its control flow, how each fork depends on the EAPI,
and why the fork exists.

Two halves, kept apart on purpose:

- **Skeleton** (`atlas.db`, not versioned): made by a program from Portage's source at one commit. No model involved.
  Rebuilding takes seconds once `git blame` is cached.
- **Reasons** (`cards/*.jsonl`, versioned): written by a model, one card per function. A program rejects any reason whose
  quote is not found verbatim in the source it names. A card is `stale` when the function changed since.

## Use

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
git clone --bare https://github.com/gentoo/portage.git .cache/portage.git
.venv/bin/python -m atlas.build [COMMIT]                 # skeleton
.venv/bin/python -m atlas.bugs comments lib/portage/dep/ # bug summaries, and discussions for these files
.venv/bin/python -m atlas.cards import                   # reasons
.venv/bin/python -m atlas.ask                            # lists the questions it answers
.venv/bin/python -m atlas.check                          # skeleton against independent counts
.venv/bin/python -m atlas.trace_check dep lib/portage/dep/__init__.py   # graph against real runs of Portage's tests
.venv/bin/python -m atlas.export_web OUTDIR [PATH_PREFIX...]   # browsable pages (needs Graphviz)
```

`atlas.db` is plain SQLite: see `SCHEMA` in `atlas/build.py`.

The pages are static. Serve them from the site root: they load `/assets/css/style.css` from the site around them
and expect to live in `atlas/`, so export to `SITE/atlas`. Suspected defects are not exported.

When and how to update the databases: `UPDATING.md`.

## Portuale

```
.venv/bin/python -m atlas.portuale [REPO] [REVISION]     # portuale.db, from ../portuale
ATLAS_DB=portuale.db .venv/bin/python -m atlas.ask func NAME
.venv/bin/python -m atlas.compare                        # Portage functions and their Portuale counterparts
.venv/bin/python -m atlas.check_portuale                 # fork counts against a second walk
```

Portuale's reasons are not generated: they are its own `LLM/code-notes` sections (table `note`). The pairs with Portage
come from its `// Portage:` comments and notes (table `portage_ref`), so a missing pair can also be a missing comment.
Calls are matched by name. Forks written inside macro bodies are not seen, and Rust forks have no EAPI outcomes.

## What it means

- A *fork* is one row of `branch`. Kinds `if elif while until for try match case switch and or assert` have a node in the
  control-flow graph; `bool-*`, `ternary`, `comp-if` and `expansion` are forks inside one statement.
- `guards` lists the enclosing forks and the arm taken. An early `return` higher up is not a guard: follow `edge`.
- `branch_eapi.outcome` is `true`, `false`, or `depends` (other facts decide as well). Column `None` is Portage's permissive
  mode without an EAPI, `unsupported` an EAPI it does not know. The values come from running Portage's own tables.
- EAPI 10 is the column `10-pre`: this Portage accepts only that testing name, and treats plain `10` as `unsupported`.
  `ask eapi 9 10` maps it for you.
- `branch_eapi_info.origin` says whose EAPI is tested. `caller` means a parameter: `ask flow` shows what callers pass.
- `call.how` is how a call was resolved. `by-name` and `unique-name` are guesses by method name; the others are exact
  up to monkey-patching.
- `reason.source`: `comment docstring commit bug pms` is documented; `code` means the reason was read off the code, not found
  in writing; `unknown` means nobody wrote it down where we looked.

## Known limits

- Implicit exceptions are one edge from each `try` to its handlers, not one per statement; outside `try` they are not drawn.
- A `finally` body is one shared piece of graph, so some paths in the graph mix two ways of reaching it.
- Reasons are model-written. In a random sample of 81 from the pilot, a stronger model judged 59% good, 28% mere
  restatements, 7% badly sourced and 5% wrong. `reason.note` holds the verdict where a reason was reviewed.
- `depgraph.py` is weaker than the pilot. All 786 reasons read off the code were reviewed once; 146 (19%) were wrong
  and are removed (`why` null, old text in `refuted`). The reviewers did not agree on the bar: two random samples
  gave 37% and 24% wrong, the pass over the remaining 663 gave 17%, so wrong reasons have probably survived. Of the
  716 reasons with a written source only 31 were reviewed (16% wrong in that sample).
- C: macros hide some forks in `src/` (`SET_ADD`, `COND_SET`…); `file.status` lists the lines the grammar could not read.
- Complete paths are not enumerated: their number is exponential. Query the graph instead.
- Portage's tests and Meson files are not indexed (`file.status`, `left out: …`).
- Bug and commit texts are third-party data.

## License

GNU General Public License version 2, as Portage (`LICENSE`). The cards quote Portage's code, comments, docstrings and
commit messages. They also quote Gentoo bug comments and the Package Manager Specification: those quotations stay
under their authors' own terms.

## Scenarios: Portage and Portuale side by side

`scenarios/cases/` run the same case with both programs
(`reports/portuale-compare-pilot.md` says what they found). `PATH-TO-emerge` is
a link named `emerge` to a built `portuale` binary.

    python -B scenarios/run.py PATH-TO-emerge
    python -B scenarios/run.py --backlog 1377,1286-1290 PATH-TO-emerge
    python -B scenarios/run.py --rows 7,154-160 PATH-TO-emerge

Each output line gives the row, its state, Portuale's backlog number, the case's
log and the command; in the log, `[run N]` marks that command.
`scenarios/backlog.tsv` maps rows to backlog numbers: add a line there when a
row is filed.
