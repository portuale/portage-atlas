# Portage against Portuale on linked resolver functions

2026-12-24. Portage `327efffc9`, Portuale `4f1e2099e`. Four Sonnet agents, five
pairs each. Model-written: check before using.

## How far to trust it

- "Confirmed" means a scenario run with both programs shows the difference. All
  scenarios were run a second time; their output was read for most rows, not all.
- The pilot ran Portage through `ResolverPlayground`, not through the `emerge`
  command line. The later check below also used the installed `emerge`.
- Causes and source lines are the agents'. One was checked and is wrong: an agent
  called `rebuild_if_entries` dead code, but `resolve/assemble.rs:115` calls it.
- The scenarios are built to reach a branch. How often users meet them is not
  measured.

The scenarios are in `scenarios/cases/`. `python -B scenarios/run.py [EMERGE]`
reruns the checks for rows 1-78 and says which are still present. All 78 are
present with Portuale `55bcd2799` (rows 1-50 also with `707acaece`). The checks
look at Portuale's output only: they do not test what Portage does.

## Check by the Portuale session

Reported by that session on 2026-12-24, not rerun here. All 18 reproduce, with
its current build, with both `/usr/bin/emerge` 3.0.84 and `ResolverPlayground`.
They are filed as #1212-#1229 (portuale `072eeab4f`, branch
`backlog/open-1222`, not yet in main then; merged since). Nothing is fixed.

- Row 11 shows only at `--backtrack=1`.
- Row 15 counts only when the added dependency is installed; otherwise Portage's
  plan lacks it.
- Row 16 was checked against the playground only, because the host has `curl`
  and `systemd` installed.
- To run the installed `emerge` on a playground, drop `PORTAGE_REPOSITORIES` and
  `PORTAGE_RUNNING_ROOT` and set `SYSROOT` to the playground's `eroot`.

## Portuale gives the user less than Portage

| # | Difference | Case | Portuale backlog |
|---|---|---|---|
| 1 | `--rebuild-if-*` with an atom request does not rebuild the dependent in world | `g1_rb_atom` | #1212 |
| 2 | `--rebuild-if-*` rebuilds cascade to indirect dependents | `g1_rb_cascade`, `g4_rebuild` | #1213 |
| 3 | `--usepkg --rebuild-if-*` installs the stale binary of the parent | `g1_rb_binary`, `g4_rebuild_bin` | #1214 |
| 4 | A new slot rebuilds a package that depends on another slot | `g4_rebuild` | #1215 |
| 5 | `--backtrack=0` drops the rebuild and exits 0 | `g4_rebuild` | #1216 |
| 6 | An older version that exists only as binary is not used to break a cycle | `g3_oldbin` | #1217 |
| 7 | `--usepkgonly`: a binary-only replacement of a stale `:=` parent fails | `g3_slotop` | #1218 |
| 8 | The note says that parent "was not rebuilt" while the plan reinstalls it | `g3_slotop` | #1219 |
| 9 | A binary with other USE flags than a `[foo]` dependency asks for is refused | `g1_ignored_binary` | #1220 |
| 10 | No "binary packages have been ignored" notice | `g1_ignored_notice` | #1221 |
| 11 | A `:=` conflict with a binary parent fails at `--backtrack=1` | `g1_abi_binary` | #1222 |
| 12 | `:=` rebuild fails when the parent ebuild changed SLOT without a new version | `g2_slotmove`, `g2_binslot` | #1223 |
| 13 | A second, newer JDK is installed although an installed provider satisfies the virtual (without `-u`) | `g2_virt` | #1224 |
| 14 | `--backtrack=0` fails on a slotted virtual | `g3_virt2` | #1225 |
| 15 | A flag-off cycle break that Portage performs is refused | `g1_cb_disable`, `g2_adds` | #1226 |
| 16 | `--cycle-break` with two slots of one package: the final build is ordered before the other slot it needs | `g4_cycle_child` | #1227 |
| 17 | On an unsolvable cycle, the error is followed by "will be merged before their runtime dependencies" | `g3_ign` | #1228 |
| 18 | A `\|\|` group with one satisfiable atom out of two is taken, and the run fails | `g4_similar` | #1229 |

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

## Second round: 25 more pairs

2026-12-24. Portage `327efffc9`, Portuale `707acaece`. Five Sonnet agents, five
pairs each, mostly `depgraph.py`. Portage ran through `ResolverPlayground` only.
The cases are in `scenarios/cases/` (`g5_` to `g9_`). Some take a variant name
as argument. Rows 1-18 are still present with this Portuale.

### Check by the Portuale session

Reported by that session on 2026-12-24, not rerun here. It reran every row with
its current build, `ResolverPlayground` and `/usr/bin/emerge` 3.0.84, and filed
#1231-#1261 (portuale `a004a467e`, branch `backlog/open-1222`, not yet in main then; merged since).
Nothing is fixed. It found no duplicate in its open backlog (#1185 is close to
row 28, in the opposite direction). All rows reproduce, with these limits:

- Row 27 rests on the playground only: its `emerge` run did not treat the fixture
  root as the running root.
- Row 31 is a defect only for `DEPEND`. With `RDEPEND` or `PDEPEND` the upgrade
  would break the package.
- Row 40 is worse than written below: with `!!` and nothing needing the blocked
  package, Portage uninstalls it and succeeds, Portuale fails.
- Row 43 is not filed: it concerns EAPI 5 only, and Portuale's owner does not
  count old-EAPI differences as bugs.
- Rows 41, 49 and 50 are declared cuts: 41 in the source
  (`crates/portuale/src/pretend/final_gates.rs`, `failure_gates`), 49 in
  `LLM/code-notes/portage-repo/reinstall.md`, 50 in
  `LLM/code-notes/portage-repo/slot_operator/force_scan.md`.
- With `--rebuild-if-new-slot=n` or `--ignore-built-slot-operator-deps=y`
  (`g9_probeopts`) Portage rebuilds `b` and Portuale does not. Not filed.

### Wrong or broken result

| # | Difference | Case | Portuale backlog |
|---|---|---|---|
| 19 | An installed blocker of a slot not walked is ignored once another slot is; exit 0 | `g6_slotscan` | #1231 |
| 20 | `-u lib` upgrades and leaves an installed `\|\|` consumer broken, no warning | `g7_orarm` | #1232 |
| 21 | `--complete-graph-if-new-ver=n`: an upgrade with a USE or sub-slot change breaks a world dependency | `g7_completeauto` | #1233 |
| 22 | A blocker in an unchosen `\|\|` branch stops the update of the installed old slot | `g5_greedy_or` | #1234 |
| 23 | A package needed only by the losing instance still constrains: a downgrade or older version, plus an orphan | `g8_solve_indirect` | #1235 |
| 24 | Two linked conflicts at `--backtrack=0`: a broken plan, exit 0 | `g8_solve_cross` | #1236 |
| 25 | In the same case the skipped-update warning names one package of two | `g8_solve_cross` | #1237 |
| 26 | `\|\| ( b ) \|\| ( b:1 )` installs two slots of `b` | `g6_minor` | #1238 |
| 27 | In a runtime cycle, a new `sys-apps/portage` is merged before its dependency | `g6_order` | #1239 |
| 28 | `--pretend --fetchonly` with mutually blocking packages exits 0 and says nothing | `g6_fetch` | #1240 |

### Fails or plans nothing where Portage works

| # | Difference | Case | Portuale backlog |
|---|---|---|---|
| 29 | An installed `:=` child whose ebuild moved sub-slot and is masked or keyworded makes the run fail | `g9_slotprobe mask` | #1241 |
| 30 | After that rebuild without `-u`, other consumers of the old sub-slot are not rebuilt | `g9_probecascade` | #1242 |
| 31 | A build dependency on an older version of itself: `-uD` plans nothing | `g7_selfdep` | #1243 |
| 32 | `--with-bdeps=y`: a binary with a missing or masked build dependency aborts the run | `g7_bindeps` | #1244 |
| 33 | `--with-bdeps=y`: a blocker in a binary's `DEPEND` fails the run | `g7_bindeps` | #1245 |
| 34 | `--buildpkgonly` refuses an upgrade whose dependency the installed version satisfies | `g8_bpo` | #1246 |
| 35 | Path arguments (binary package, ebuild, installed file) are rejected | `g8_args` | #1247 |
| 36 | The bare name of a binary-only or ebuild-less package is not found | `g8_args` | #1248 |
| 37 | `emerge world` and `emerge system` without `@` fail | `g8_world` | #1249 |

### Missing or wrong information, option ignored

| # | Difference | Case | Portuale backlog |
|---|---|---|---|
| 38 | `--autounmask` with `KEYWORDS` empty or `-*`: no `**` change proposed, exit 0 | `g5_nokw2` | #1250 |
| 39 | `--autounmask` reports the keyword mask and hides the failing `REQUIRED_USE` | `g9_autounmask two` | #1251 |
| 40 | A blocker against an installed package is reported as "masked by package.mask" | `g6_maskmsg` | #1252 |
| 41 | The blocker error has no "pulled in by" list (declared) | `g6_blockmsg` | #1253 |
| 42 | `--newuse` rebuilds for a flag masked by `package.use.mask` | `g5_pkgmask` | #1254 |
| 43 | EAPI 5 `--root-deps=rdeps` still merges `DEPEND` | `g7_rootdeps` | not filed |
| 44 | `--update-if-installed` with a masked package: nothing planned, exit 0 | `g8_uii` | #1255 |
| 45 | `--resume --exclude` is ignored | `g8_resume` | #1256 |
| 46 | `--resume` replays the saved order, which may no longer build | `g8_resume` | #1257 |
| 47 | `--resume --pretend --verbose` shows no repository, USE or size | `g8_resume_repo` | #1258 |
| 48 | `--resume` keeps a package whose dependency now needs a USE flag nothing provides | `g8_resume` | #1259 |
| 49 | `--changed-slot` still takes a binary with the old SLOT (declared) | `g5_changedslot` | #1260 |
| 50 | `--exclude` is ignored by the sub-slot probe (declared) | `g9_probeopts` | #1261 |

Options Portuale refuses with a "not implemented" message: `--usepkg-exclude-live`,
`--nobindeps`, `--verbose-missing-ebuilds`, `--autounmask-write`,
`--autounmask-unrestricted-atoms`, `--ignore-soname-deps=n`.

### Better or open

- `--autounmask=n`: Portuale silently installs an older version; Portage fails.
- Self blocker `!!<a-2` in `a-2`: Portage refuses the upgrade, Portuale upgrades.
- A `@system` member with no ebuild under `@world`: Portuale only warns.
- `--resume`: an installed dependency with a missing dependency is accepted.
- A runtime self-dependency on an older version: Portage merges and leaves it
  broken, Portuale does not upgrade.
- A blocked newest version: Portuale takes an older one, Portage refuses (declared).

Read in the code, not run: `--rebuild-if-new-slot=n` and complete mode; the
`::repo` of a resumed package; two rules of the changed-dependency check.

### Cost

Agents: 822,000 tokens (157k, 154k, 159k, 192k, 160k).

## Third round: the rest of the resolver

2026-12-24. Portage `327efffc9`, Portuale `55bcd2799`. Five Sonnet agents, 62
functions of `depgraph.py`: the 42 with a linked Portuale function and 6 or more
forks that were left, and 20 with no link. Portage ran through
`ResolverPlayground` only. All cases were rerun and both outputs read for every
row below. `scenarios/run.py` checks rows 51-78; all are present. Not filed in
Portuale's backlog; the agents found none of them already there.

### Wrong or broken result

| # | Difference | Case |
|---|---|---|
| 51 | `--usepkgonly` plans a binary built for another CHOST | `g10_chost` |
| 52 | `--usepkg`: a new sub-slot plus the old binary of its consumer, no warning | `g11_slotbt newparent` |
| 53 | The same stale binary with the child not installed: the old child is installed instead of rebuilding the parent (declared) | `g11_slotbt bins_bare` |
| 54 | An ebuild with an empty `SLOT` is planned | `g10_invalid` |
| 55 | The automatic cycle break builds against a partner that lacks the required USE flag; Portage refuses | `g13_bootdep need` |
| 56 | The automatic cycle break lists an outside consumer before the cycle is built | `g13_bootdep top` |
| 57 | `--quickpkg-direct=y` with another `ROOT` plans a merge into the running root | `g14_quickpkg` |
| 58 | `--changed-deps` compares with the ebuild of another repository: needless rebuild and repository switch | `g13_cdrepo` |
| 59 | The USE change it suggests breaks `REQUIRED_USE` | `g11_use requse` |

### Fails or misses work where Portage does not

| # | Difference | Case |
|---|---|---|
| 60 | A malformed `REQUIRED_USE` in one version aborts `-uD @world` | `g10_requse_world` |
| 61 | `--usepkgonly --use-ebuild-visibility=y` rejects every binary | `g10_ebvis2` |
| 62 | `--depclean` refuses when the ebuild's `SLOT` differs from the installed one | `g10_slotfb_depclean` |
| 63 | `-u <atom>` fails when the installed package has only masked ebuilds (code note) | `g13_reinst kw` |
| 64 | A user set that nests `@system` fails: "set not found" | `g12_sets nested` |
| 65 | `@module-rebuild`, `@live-rebuild` and other built-in sets fail as arguments; also seen on the real system | `g12_sets dynamic` |
| 66 | `--deep=N`: a `virtual/` package counts as one more level, updates are missed | `g14_virtdepth` |
| 67 | `-uD`: an installed `\|\|` provider gone from the tree is replaced by another | `g13_orvis gone` |
| 68 | The same without `-u` | `g13_orvis_new gone` |
| 69 | `--oneshot` on a package whose sub-slot moved: consumers are not rebuilt (declared) | `g12_probe norevbump` |

### Missing or wrong information

| # | Difference | Case |
|---|---|---|
| 70 | No "updates are masked by LICENSE changes" notice | `g12_license` |
| 71 | An installed license-masked package is not listed (declared) | `g14_instmask_dep` |
| 72 | A `package.mask`ed world package is reported without the reason | `g14_instmask` |
| 73 | The `package.provided` warning says `args` for a world entry and gives no fix (declared) | `g14_provided` |
| 74 | A binary ignored for changed dependencies gets no notice | `g14_binchdeps` |
| 75 | A malformed `LICENSE` is reported as a license mask, without the error | `g10_invalid` |
| 76 | A binary without an ebuild: the reason "ebuild not available" is lost | `g10_ebvis` |
| 77 | `--nodeps`: no "update skipped" warning | `g12_nodeps` |
| 78 | `--changed-deps-report=y` names a package from another repository that did not change | `g13_cdrepo` |

### Better, open or not run

- Two installed slots, the lower one pins the child: Portage upgrades and breaks
  it, Portuale holds it.
- A `REQUIRED_USE` case with an older version that fits: Portuale installs it,
  Portage refuses.
- `--nodeps` with two versions of one slot: Portuale fails, Portage lists both.
- `--changed-deps-report=y` with dynamic dependencies: only Portuale prints.
- Read in the code, not run: `--autounmask-continue` records no change;
  `=cat/pkg-1` records no slot in world (declared); the parallel scheduler has no
  implicit libc edges; world is written after the merge, not before.

### Cost

Agents: 899,000 tokens (144k, 204k, 194k, 201k, 155k).
