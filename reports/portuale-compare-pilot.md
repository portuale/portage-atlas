# Pilot: Portage against Portuale on 20 linked resolver functions

2026-12-24. Portage `327efffc9`, Portuale `4f1e2099e`. Four Sonnet agents, five
pairs each. Model-written: check before using.

## How far to trust it

- "Confirmed" means a scenario run with both programs shows the difference. All
  scenarios were run a second time; their output was read for most rows, not all.
- Portage runs through `ResolverPlayground`, not through the `emerge` command
  line, so a difference caused by command-line defaults is possible.
- Causes and source lines are the agents'. One was checked and is wrong: an agent
  called `rebuild_if_entries` dead code, but `resolve/assemble.rs:115` calls it.
- The scenarios are built to reach a branch. How often users meet them is not
  measured.

The scenarios are in `scenarios/cases/`. `python -B scenarios/run.py [EMERGE]`
reruns the checks for the 18 rows of the first table and says which are still
present. All 18 are present with Portuale `4f1e2099e`.

## Portuale gives the user less than Portage

| # | Difference | Case |
|---|---|---|
| 1 | `--rebuild-if-*` with an atom request does not rebuild the dependent in world | `g1_rb_atom` |
| 2 | `--rebuild-if-*` rebuilds cascade to indirect dependents | `g1_rb_cascade`, `g4_rebuild` |
| 3 | `--usepkg --rebuild-if-*` installs the stale binary of the parent | `g1_rb_binary`, `g4_rebuild_bin` |
| 4 | A new slot rebuilds a package that depends on another slot | `g4_rebuild` |
| 5 | `--backtrack=0` drops the rebuild and exits 0 | `g4_rebuild` |
| 6 | An older version that exists only as binary is not used to break a cycle | `g3_oldbin` |
| 7 | `--usepkgonly`: a binary-only replacement of a stale `:=` parent fails | `g3_slotop` |
| 8 | The note says that parent "was not rebuilt" while the plan reinstalls it | `g3_slotop` |
| 9 | A binary with other USE flags than a `[foo]` dependency asks for is refused | `g1_ignored_binary` |
| 10 | No "binary packages have been ignored" notice | `g1_ignored_notice` |
| 11 | A `:=` conflict with a binary parent fails at `--backtrack=1` | `g1_abi_binary` |
| 12 | `:=` rebuild fails when the parent ebuild changed SLOT without a new version | `g2_slotmove`, `g2_binslot` |
| 13 | A second, newer JDK is installed although an installed provider satisfies the virtual (without `-u`) | `g2_virt` |
| 14 | `--backtrack=0` fails on a slotted virtual | `g3_virt2` |
| 15 | A flag-off cycle break that Portage performs is refused | `g1_cb_disable`, `g2_adds` |
| 16 | `--cycle-break` with two slots of one package: the final build is ordered before the other slot it needs | `g4_cycle_child` |
| 17 | On an unsolvable cycle, the error is followed by "will be merged before their runtime dependencies" | `g3_ign` |
| 18 | A `\|\|` group with one satisfiable atom out of two is taken, and the run fails | `g4_similar` |

Portuale's notes declare part of 3 (only kept installed parents) and part of 15.

## Portuale does better, or the call is open

| Difference | Case |
|---|---|
| Portage's plan for a flag-off break lacks the dependency the flag adds (related to `cycle-break-disabled-flag.md`) | `g2_adds` |
| Portuale breaks cycles that go through an installed package or a dropped USE dependency; Portage refuses | `g1_cb_installed`, `g1_cb_weaker` |
| `--usepkg`: Portage downgrades the child, Portuale reinstalls the binary parent | `g3_slotop` |
| World atom whose ebuild moved slot: only Portuale warns | `g2_worldslot` |
| Without `--cycle-break`, Portuale builds twice on its own, even against `package.use` (declared; open call) | `g2_auto`, `g4_cycle_bootstrap` |
| A flag set through `package.env` is left alone; Portage proposes changing it | `g4_cycle_env` |

## Cost

Agents: 606,000 tokens (145k, 178k, 137k, 145k). Main session: about 110,000
written to the cache, 1.9 million read back, 20,000 generated.
