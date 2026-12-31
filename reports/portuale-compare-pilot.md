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
row below. `scenarios/run.py` checks rows 51-78; all are present.

### Check by the Portuale session

Reported by that session on 2026-12-24, not rerun here. It reran the rows with
`/usr/bin/emerge` 3.0.84 and filed #1262-#1285 (portuale `54d19377f`). Nothing
is fixed. Rows 58 and 78, 67 and 68, 71 and 72 share an entry. Row 55 is not
filed: the temporary bootstrap build ignores other packages' `[flag]`
dependencies on purpose, by a rule of Portuale's owner. It did not locate the
declarations of rows 53, 63, 69, 71 and 73; row 69 leaves an installed consumer
broken. Rows 59 and 72 are worded as it corrected them.

### Wrong or broken result

| # | Difference | Case | Portuale backlog |
|---|---|---|---|
| 51 | `--usepkgonly` plans a binary built for another CHOST | `g10_chost` | #1262 |
| 52 | `--usepkg`: a new sub-slot plus the old binary of its consumer, no warning | `g11_slotbt newparent` | #1263 |
| 53 | The same stale binary with the child not installed: the old child is installed instead of rebuilding the parent (declared) | `g11_slotbt bins_bare` | #1264 |
| 54 | An ebuild with an empty `SLOT` is planned | `g10_invalid` | #1265 |
| 55 | The automatic cycle break builds against a partner that lacks the required USE flag; Portage refuses | `g13_bootdep need` | not filed |
| 56 | The automatic cycle break lists an outside consumer before the cycle is built | `g13_bootdep top` | #1266 |
| 57 | `--quickpkg-direct=y` with another `ROOT` plans a merge into the running root | `g14_quickpkg` | #1267 |
| 58 | `--changed-deps` compares with the ebuild of another repository: needless rebuild and repository switch | `g13_cdrepo` | #1268 |
| 59 | It suggests a USE change that breaks `REQUIRED_USE` and does not say so; Portage suggests it too, then names the constraint | `g11_use requse` | #1269 |

### Fails or misses work where Portage does not

| # | Difference | Case | Portuale backlog |
|---|---|---|---|
| 60 | A malformed `REQUIRED_USE` in one version aborts `-uD @world` | `g10_requse_world` | #1270 |
| 61 | `--usepkgonly --use-ebuild-visibility=y` rejects every binary | `g10_ebvis2` | #1271 |
| 62 | `--depclean` refuses when the ebuild's `SLOT` differs from the installed one | `g10_slotfb_depclean` | #1272 |
| 63 | `-u <atom>` fails when the installed package has only masked ebuilds (code note) | `g13_reinst kw` | #1273 |
| 64 | A user set that nests `@system` fails: "set not found" | `g12_sets nested` | #1274 |
| 65 | `@module-rebuild`, `@live-rebuild` and other built-in sets fail as arguments; also seen on the real system | `g12_sets dynamic` | #1275 |
| 66 | `--deep=N`: a `virtual/` package counts as one more level, updates are missed | `g14_virtdepth` | #1276 |
| 67 | `-uD`: an installed `\|\|` provider gone from the tree is replaced by another | `g13_orvis gone` | #1277 |
| 68 | The same without `-u` | `g13_orvis_new gone` | #1277 |
| 69 | `--oneshot` on a package whose sub-slot moved: consumers are not rebuilt (declared) | `g12_probe norevbump` | #1278 |

### Missing or wrong information

| # | Difference | Case | Portuale backlog |
|---|---|---|---|
| 70 | No "updates are masked by LICENSE changes" notice | `g12_license` | #1279 |
| 71 | An installed license-masked package is not listed (declared) | `g14_instmask_dep` | #1280 |
| 72 | The "installed packages are masked" block is missing for a `package.mask`ed world package | `g14_instmask` | #1280 |
| 73 | The `package.provided` warning says `args` for a world entry and gives no fix (declared) | `g14_provided` | #1281 |
| 74 | A binary ignored for changed dependencies gets no notice | `g14_binchdeps` | #1282 |
| 75 | A malformed `LICENSE` is reported as a license mask, without the error | `g10_invalid` | #1283 |
| 76 | A binary without an ebuild: the reason "ebuild not available" is lost | `g10_ebvis` | #1284 |
| 77 | `--nodeps`: no "update skipped" warning | `g12_nodeps` | #1285 |
| 78 | `--changed-deps-report=y` names a package from another repository that did not change | `g13_cdrepo` | #1268 |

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

## Fourth round: configuration, profiles, atoms and USE

2026-12-24. Portage `327efffc9`, Portuale `55bcd2799`. The 29 linked
functions of `dep/`, `dep_check.py` and `package/ebuild/config*.py`. All cases
were rerun against the pinned Portage and both outputs read for every row below.
`scenarios/run.py` checks rows 79-113; all are present.

### Check by the Portuale session

Reported by that session on 2026-12-24, not rerun here. All 35 rows showed on its
current build and are filed as #1286-#1318 (portuale `707ebe505`), in row order;
nothing is fixed. Rows 79 and 80 share #1286. Row 91 is not filed: EAPI 5 only.
Row 84 (#1290): PMS says a profile `-atom` does "not necessarily" remove a
repository mask, so both behaviours are allowed; filed with that note. It did not
recheck the "declared" marks; #959 decided the order of equally specific atoms
only, not row 88. Its build also reads rows 19, 24 and 25 as gone.

### Pure functions: equal on real input

`scenarios/fuzz.py` fed both programs the metadata of the 33,484 ebuilds of the
local tree, and seeded mutations of it. No difference in version comparison and
validation (197,614 inputs), atom parsing, matching and ordering (219,354),
`use_reduce` (178,416) or `REQUIRED_USE` reduction (8,748). `REQUIRED_USE`
checking differs in 70 of 11,286, all on the empty group `( )`, which only the
mutations contain (declared by Portuale).

`scenarios/hostuse.py` compared the USE flags both show for one ebuild of every
visible package, on the real configuration: 19,164 packages, no difference.

The differences below all need input the local system does not have.

### Wrong or broken result

| # | Difference | Case |
|---|---|---|
| 79 | A `\|\|` nested in an arm ranks that arm as unavailable: another arm is merged | `g15_orbatch` |
| 80 | The same: `--depclean` selects the two installed packages Portage keeps (`-uD @world` also adds the other arm) | `g15_depclean`, `g15_world` |
| 81 | A `virtual/` arm is not expanded and counts as installed: a new provider is pulled although another arm is installed | `g15_orbatch` |
| 82 | A `package.provided` arm does not satisfy its group | `g15_provided` |
| 83 | A profile parent reached twice is applied once: other global USE and variables | `g16_parents` |
| 84 | A profile `package.mask` `-atom` removes the repository's mask, and the package is merged; Portage keeps it masked (PMS not checked) | `g16_formats2` |
| 85 | `export VAR=...` lines in `make.conf` and in env files are ignored | `g16_incr`, `g16_penv` |
| 86 | `USE_EXPAND` variables from `package.env` or `env.d` enable no flag | `g16_penv` |
| 87 | With `USE="-* ..."` in the environment, its `VIDEO_CARDS` is dropped | `g16_incr` |
| 88 | `package.use` and `package.env` apply in line order, not by atom specificity (declared) | `g16_order` |
| 89 | `env.d` variables are missing from the phase environment | `g16_env 9` |
| 90 | EAPI 9 still exports `D`, `ED`, `ROOT`, `USE` and others | `g16_env 9` |
| 91 | EAPI 5 has no `PORTDIR` and `ECLASSDIR` in phases | `g16_env 5` |
| 92 | `${EROOT}` and `${PORTDIR}` in `make.conf` expand to nothing | `g16_incr` |
| 93 | A syntax error or a missing `source` file in `make.conf` is accepted; Portage aborts | `g16_validate` |

### Fails or misses work where Portage does not

| # | Difference | Case |
|---|---|---|
| 94 | `--usepkg`, `--usepkgonly`: the `\|\|` arm is chosen on the ebuilds, one without a binary | `g15_binarm` |
| 95 | A virtual arm whose dependency needs a masked flag or package is chosen | `g15_virtarm` |
| 96 | `--depclean` refuses over an installed virtual arm with a missing dependency | `g15_depclean` |
| 97 | Two `\|\|` groups sharing a package: the common one is not preferred, fails when the two arms block | `g15_overlap` |
| 98 | A downgrade arm ties with a nonexistent one; Portage downgrades | `g15_demoted` |
| 99 | `--onlydeps` of a package whose `\|\|` names an older version of itself plans nothing | `g15_orbatch3` |
| 100 | `ACCEPT_LICENSE` in `make.conf` replaces the profile's value: a profile `* -@EULA` is lost (declared) | `g16_lic_stack` |
| 101 | `ACCEPT_LICENSE` from the environment replaces instead of adding (declared) | `g16_lic` |
| 102 | `ACCEPT_LICENSE` in a `package.env` file is ignored | `g16_lic` |
| 103 | `-interactive` or `-bindist` alone refuses every `PROPERTIES` or `RESTRICT` token (declared) | `g16_restrict_stack` |
| 104 | A comment after a `parent` line makes every command fail | `g16_parents` |

### Missing or wrong information

| # | Difference | Case |
|---|---|---|
| 105 | A `use.masked` arm after a missing one: the error names the missing package instead | `g15_orbatch2` |
| 106 | An empty profile `parent` file is accepted | `g16_parents` |
| 107 | The `RESTRICT` and `PROPERTIES` mask reasons omit the refused token | `g16_lic` |
| 108 | No warning for an undefined or circular license group | `g16_lic` |
| 109 | No `INVALID ACCEPT_KEYWORDS` warning | `g16_validate` |
| 110 | No warning for an invalid `BINPKG_FORMAT` or `BINPKG_COMPRESS` | `g16_validate` |
| 111 | No warning when `make.profile` is missing | `g16_validate` |
| 112 | No warning for a `package.env` line naming a missing file | `g16_penv` |
| 113 | `portageq envvar` prints the last raw value of incremental variables | `g16_vars` |

### Better, open or not run

- Several range atoms for one package in `package.use`: Portage takes the closest
  version, Portuale the last line (declared, #959 closed).
- `USE_ORDER` set in `make.conf` is ignored.
- Read in the code, not run: binding a `:=` atom ignores its USE dependencies
  when choosing the installed slot; no "`SYSROOT` must be `/`" check.
- EAPI 10 environment: not compared.

### Cost

Agents: 402,000 tokens (190k, 212k).

## Fifth round: merge and the installed database

2026-12-24. Portage `327efffc9`, Portuale `55bcd2799`. Four Sonnet agents, 89
pairs: merging into `ROOT`, removal, preserved libraries, `CONFIG_PROTECT`,
env-update, the installed-package database, binary packages.

`scenarios/merge.py` installs for real with both programs, each into its own
`ROOT`, inside a user and mount namespace that hides the host configuration,
package database and `/var/tmp`, and compares files and database after every
step. Portage ran from the pinned source with its own `emerge`. Rows 114-153 were
rerun; `scenarios/run.py` checks them. None was found filed in Portuale's
backlog except where noted.


Preserved libraries behaved alike in every scenario tried (soname bump, rebuild,
removal, `RUNPATH`, library chain, takeover, slots), as did `._cfg` numbering,
and installing with one program then upgrading or removing with the other.

### Destroys or leaves wrong files and database

| # | Difference | Case |
|---|---|---|
| 114 | `-C @system`, `@world`, `@installed`, `@selected` remove the members; Portage refuses these sets | `g18_sets` |
| 115 | `--depclean` with an empty world and no `@system` removes everything; Portage aborts | `g18_sel` |
| 116 | `/bin -> usr/bin`: a package silently overwrites another's file; removing the first then deletes it | `g17_misc` |
| 117 | Two different files that land on one path through `lib64 -> lib` are merged, one is lost | `g17_collide` |
| 118 | `PORTAGE_PACKAGE_EMPTY_ABORT` is ignored: an empty upgrade removes all files | `g17_collide` |
| 119 | A setuid file with a hard link outside the package is upgraded or removed; the link keeps the old binary | `g18_files`, `g17_collide` |
| 120 | `env.d` `COLON_SEPARATED` and `SPACE_SEPARATED` are ignored: `XDG_DATA_DIRS` keeps one file's value | `g19_env syntax` |
| 121 | `env.d` continuations, `export`, quotes and comments are dropped or garbled | `g19_env syntax` |
| 122 | No env-update after a removal: `PATH`, `LDPATH`, `CONFIG_PROTECT` of removed packages stay | `g19_env stack` |
| 123 | A comment added to `ld.so.conf` is lost when nothing else changes | `g19_env ldso` |
| 124 | `quickpkg` stores directories as 0700; merging it gives `/usr` 0700 (#1153 covers ownership, not modes) | `g20_dirmodes` |
| 125 | `unmerge-backup` packages lose directory modes (0750, 1777) | `g20_dirmodes` |
| 126 | `-C @myset` leaves the set in `world_sets`, so it comes back | `g18_sel` |
| 127 | `-C --deselect=n` still removes the world entry | `g18_sel` |
| 128 | An empty `.keep*` file is config-protected | `g17_config` |
| 129 | A rejected update of a deleted config file is remembered as offered and not offered again | `g17_config2` |
| 130 | Removal ignores `PORTAGE_TMPDIR` of `make.conf`: phases run in `/var/tmp/portage` | `g20_unmergetmp` |
| 131 | An installed entry without `environment.bz2` runs the environment left by an earlier failed removal | `g18_stale4` |

### Fails where Portage works

| # | Difference | Case |
|---|---|---|
| 132 | A file that becomes a directory, or the reverse, stops the merge; Portage renames to `.backup.0000` | `g19_dir`, `g17_types` |
| 133 | An installed `env.d` `PATH` without `/usr/bin` breaks every later build | `g19_path` |
| 134 | `COLLISION_IGNORE` is ignored: a shared `.pyc` or `/lib/modules` file refuses the second package | `g17_collide` |
| 135 | `-C 'dev-libs/*'`: "invalid atom" | `g18_sel` |
| 136 | `ebuild X unmerge` with a failing `pkg_prerm` or `pkg_postrm` stops halfway | `g18_cmd` |
| 137 | An installed entry without `CONTENTS` cannot be removed | `g20_corrupt` |
| 138 | One non-UTF-8 byte in `CONTENTS`: the package cannot be removed or upgraded | `g20_corrupt` |
| 139 | A corrupt `environment.bz2`: removal and upgrade fail every time | `g20_corrupt` |
| 140 | `unmerge-backup` with an installed file missing: the package cannot be removed | `g18_backup` |
| 141 | An installed invalid `SLOT`: reinstalling collides with itself | `g20_badslot` |
| 142 | `quickpkg` of a package with a missing file fails | `g20_quickpkg` |
| 143 | `quickpkg @world` and other sets: "no match" | `g20_quickpkg` |
| 144 | `--noconfmem` is refused (declared) | `g17_config` |

### Missing or wrong information

| # | Difference | Case |
|---|---|---|
| 145 | No "config file needs updating" notice, ever | `g20_cfgnotice` |
| 146 | Unowned files are overwritten without a word | `g17_collide` |
| 147 | `portageq metadata`: `CATEGORY`, `PF` and environment variables are empty | `g20_auxget` |
| 148 | A corrupt preserved-libs registry is silently ignored | `g19_plib2 registry` |
| 149 | No `>>> needed` lines when removing a library | `g19_plib unmerge` |
| 150 | Malformed `profiles/updates` lines are skipped silently | `g20_badline` |
| 151 | No "Invalid db entry" warning | `g20_corrupt` |
| 152 | No QA notice for a symlink pointing into `${D}` | `g17_types` |
| 153 | `quickpkg` with an unknown atom among good ones exits 0 | `g20_quickpkg` |

### Better, open or not run

- Better in Portuale: a user's hard link keeps its mode on removal (Portage
  leaves it 000); `-C <vdb directory>` works; `INSTALL_MASK` patterns with `?`;
  `cat/pkg::repo` configuration lines follow a package move.
- Open: update files are applied by name, so a chain across years can stop
  halfway (Portage uses directory order, no better); a move onto an installed
  package hides the old entry (declared, #391) and `--depclean` then exits 1;
  a move can turn a blocker into a self-blocker; Portuale runs `pkg_prerm` of an
  entry without `EAPI`; it never removes `sys-apps/portage`, even with another
  `ROOT`; `quickpkg` drops excluded config files and, with `ROOT`, writes under
  it (declared); registry files are 0644, Portage 0660.
- Read in the code, not run: no sync after a merge (`merge-sync`); no
  read-only-filesystem check before copying; a failed unlink aborts the removal.
- Not tested: locking between concurrent runs, 32-bit and multilib libraries,
  `--quickpkg-direct` merges, signals during a merge. Several pairs have no entry
  because nobody ran them.

### Cost

Agents: 950,000 tokens (212k, 252k, 193k, 293k).

### Check by the Portuale session

As that session reports: rows 114-153 are filed as #1319-#1358, in order (row +
1205), none rejected, none fixed (commit `2e7af9dcc` on its branch
`backlog/open-1222`, not merged or pushed). With its current fixes rows 16, 19,
24, 25 and 38 read "gone". It relied on `scenarios/run.py` and reread few cases.

## Sixth round: binary packages, fetch, Manifest and ebuild phases

2026-12-24. Portage `327efffc9`, Portuale `55bcd2799`. Four Sonnet agents, 165
function pairs: the binary package index and binhosts, package formats, fetching
and Manifest, phase orchestration, the shell phase code and its helpers.

The beds are those of the fifth round, with a local HTTP server for binhosts and
mirrors. The cases behind rows 154-190 were rerun here; `scenarios/run.py` checks
the rows. None was found filed in Portuale's backlog. Missing files at `quickpkg` time, found
again, are rows 140 and 142.

`ebuild manifest` output was byte-identical, gpkg and xpak packages built by one
program installed with the other, and phase order was the same for source,
binary, reinstall, upgrade and unmerge in the scenarios tried.

### Installs or records the wrong thing

| # | Difference | Case |
|---|---|---|
| 154 | `exit 0` in a phase counts as success: an upgrade whose `src_install` exits early removes the old files, rc 0 | `g23_exit0_empty` |
| 155 | Reinstalling the same version runs the old `pkg_prerm`/`pkg_postrm` over the new environment: `pkg_postinst` then sees the old USE flags and code, and the database keeps them | `g24_reinst_use` |
| 156 | Two binhosts with the same version and `BUILD_ID`: the plan shows the higher-priority build, the other one is installed | `g21_tworepos` |
| 157 | A download into `PKGDIR` overwrites a local build of the same name and leaves its index entry stale; a later `-K` fails the digest check | `g21_binhostvar` |
| 158 | A download refused as unsigned stays in `PKGDIR`, and the next `emerge -K` installs it unchecked | `g21_binhostvar` |
| 159 | `FEATURES=keepwork`, rebuild after a USE change: the database records the old USE | `g23_resume` |
| 160 | `keepwork`, or `ebuild X install`, after editing the ebuild runs the old `src_install` | `g23_edit` |
| 161 | `RESTRICT=test` with `FEATURES=test` still sets `USE=test`: test dependencies are pulled, and a missing one fails the install | `g23_testdeps` |
| 162 | `FEATURES=test` from `package.env` runs the tests but does not set `USE=test` | `g23_test` |
| 163 | `ebuild X compile` ignores `REQUIRED_USE` | `g23_requse` |
| 164 | The build directory and `WORKDIR` are 0755 (Portage 0700): other local users can read them, set-id files in `image/` included | `g23_mode` |
| 165 | `FEATURES=fixlafiles` rewrites nothing: `.la` files, `CONTENTS` and `SIZE` differ | `g24_postinstall` |
| 166 | `preinst`/`postinst` QA checks never run: `mimeinfo.cache` and `icon-theme.cache` a package forgot are missing | `g24_xdg` |

### Fails where Portage works, or ignores a setting

| # | Difference | Case |
|---|---|---|
| 167 | Source merges ignore `DISTDIR` of `make.conf`: fetched files are fetched again, a `RESTRICT=fetch` file is not found | `g22_distdir` |
| 168 | A wrong file in `DISTDIR` is resumed instead of moved aside: the digest fails | `g22_fetch` |
| 169 | `PORTAGE_CHECKSUM_FILTER` is ignored for distfiles | `g22_fetch` |
| 170 | One unindexed, malformed `.tbz2` or `.xpak` in `PKGDIR` makes every `--usepkg` run fail | `g21_bad`, `g22_badfile` |
| 171 | A truncated gpkg, or one without `Manifest`, is planned and fails at merge; Portage builds from the ebuild | `g22_tamper2` |
| 172 | `PORTAGE_BINHOST` hosts default to `verify-signature = true`: unsigned gpkg that Portage installs are refused | `g21_binhostvar`, `g22_binhost` |
| 173 | xpak packages from a `PORTAGE_BINHOST`-only host are not offered, even with `binpkg-ignore-signature` | `g22_binhost_control` |
| 174 | `FEATURES=test-fail-continue` is ignored | `g23_test` |
| 175 | A failure in the depend phase is silent: `-u` and `-pu @world` exit 0 without a word | `g23_metafail` |
| 176 | A dropped or partial download is not kept: the next run starts from zero | `g22_fetch2` |
| 177 | A failed binhost download leaves no `.partial` or `_checksum_failure_` file | `g21_remote` |
| 178 | An HTTP index without `TIMESTAMP` is rejected; Portage uses `Last-Modified` | `g21_idx` |

### Missing or wrong information

| # | Difference | Case |
|---|---|---|
| 179 | elog messages from `pkg_pretend` are lost | `g23_log` |
| 180 | A phase killed by a signal gives no error block | `g23_die` |
| 181 | `register_success_hook` functions never run; `bashrc` is not sourced for `cleanrm` | `g23_hooks` |
| 182 | Invalid `env.d` lines are skipped silently | `g24_helpers` |
| 183 | No "Unrecognized configure options" or "jobserver unavailable" notice | `g23_qa` |
| 184 | No QA notice for an invalid `.desktop` file | `g24_postinstall` |
| 185 | "Messages for package" is printed after each package, not at the end of the run | `g24_post` |
| 186 | A failing `prerm`/`postrm` is reported for `cat/pkg-1::` (no repository), without the log line | `g24_hooks` |
| 187 | An unknown `mirror://` name is skipped without a warning | `g22_fetch2` |
| 188 | Binaries already downloaded still count in "Size of downloads" | `g21_idx` |
| 189 | `--usepkg-exclude` with `-K` says there are no binary packages, not that they are masked | `g21_select` |
| 190 | Under `umask 077` the database copy of the ebuild is 0600 | `g23_env` |

### Better, open or not run

- Better in Portuale: `doins` refuses to write outside `${D}` through a symlink
  (declared); a thick repository refuses a modified ebuild even without
  `FEATURES=strict`; a bogus `BINPKG_COMPRESS` leaves no empty package; an index
  without `PATH`, or a missing `file://` package, gives an error and not a
  traceback.
- Seen in the runs, with no check in `run.py`: downloaded binaries are not added
  to `PKGDIR/Packages`. Reported by the agents, not confirmed here:
  `PORTAGE_LOGDIR` logs lack `preinst`, `postinst` and unmerge output;
  `einfo`/`ewarn` of `pkg_preinst`/`pkg_postinst` go to stderr; the missing
  soname symlink notice bypasses elog.
- Open (declared): a binary in `PKGDIR` but not in `Packages` is installed;
  `sestante emaint binhost --fix` leaves `Packages.gz` stale, and with `ROOT` set
  it checks the wrong directory and exits 0.
- Open (effect unknown): `installsources` rewrites objects excluded by
  `dostrip -x`; no unresolved-soname notice (no control with a resolvable
  library); distfiles and logs are 0644; `ebuild install` after `qmerge` is
  skipped; `MERGE_TYPE` differs for `--buildpkgonly` `pkg_pretend` and
  `ebuild unmerge`.
- Not reproduced: an agent reported that a server index rolled back to an older
  `TIMESTAMP` is ignored in favour of the cache; on rerun both programs chose the
  same version.
- Not tested: signed packages and signing, https and ssh binhosts, sandbox and
  userpriv, `--jobs`, interrupts, global updates on binary packages. Several
  pairs have no entry because nobody ran them.

### Cost

Agents: 983,000 tokens (254k, 259k, 210k, 260k).

### Check by the Portuale session

As that session reports: rows 154-190 are filed as #1359-#1395, in order (row +
1205), none rejected, none fixed (commit `72bb25dc1` on its branch
`backlog/open-1222`, not merged or pushed). All 37 read "present" on a binary
built from that branch; rows 16, 19, 24, 25 and 38 still read "gone". No open
duplicate was found. Row 172 (#1377) is a documented safety choice: the owner
decided to keep it. Nothing from the "Better, open or not run" list was filed.

## Seventh round: commands

`emerge` actions and search, the scheduler and its logs, what the plan prints, and the programs in `bin/`.
Four Sonnet agents took 75 pairs with a Portuale counterpart and checked 75 Portage functions without one,
against Portuale `40829fb95` (about 830k agent tokens). The cases are `g25_` to `g28_`; all were rerun here,
and `scenarios/run.py` checks rows 191-235 (223 is withdrawn). The backlog was searched by
keyword only. Whether a difference is declared was taken from the agents, who read the code notes.

### Check by the Portuale session

As that session reports: filed in portuale `53f211dcc` (branch `backlog/open-1222`, not pushed); the
numbers are in `scenarios/backlog.tsv`, and all 45 rows read "present" on `40829fb95`. Row 227 joined
#1391. Not filed: 195 (owner ruling), 199 (owner rule), 223. It also reports that Portage's `etc-update`
crashed with a `SyntaxError` in this harness, so that half of row 197 is not compared (confirmed here
and removed), and that the code note on row 192 gives a wrong reason.

### Destroys, or leaves wrong files and records

| # | Difference | Case |
|---|---|---|
| 191 | `=cpv` requests for two slots of a package record the bare name in world: the next `--depclean` removes a slot the user asked for (declared) | `g25_worldslot` |
| 192 | `--jobs` without `--keep-going`: one failed build kills the builds already running; good packages are not installed and nothing says so | `g26_keepgoing` |
| 193 | `emerge --config --pretend` runs `pkg_config` and changes ROOT; Portage refuses (declared, with a wrong reason) | `g25_config` |
| 194 | Thick Manifest, second package tampered: the first one is installed and recorded in world before the failure; Portage installs nothing | `g26_pretend` |
| 195 | The automatic cycle break builds a package with `USE=""` against its `REQUIRED_USE` (declared: Portuale's owner ruled that the temporary build need not satisfy it) | `g27_bootstrap_requse` |
| 196 | `dispatch-conf` with `replace-wscomments=yes` merges an indentation-only change of a YAML file | `g28_dispatch` |
| 197 | `dispatch-conf` ignores `CONFIG_PROTECT` from make.conf: a pending update stays (declared) | `g28_dispatch` |
| 198 | The config archive is 0755 (Portage 0700): copies from 0700 directories are reachable by every user (declared) | `g28_dispatch` |

### Fails or does less where Portage works

| # | Difference | Case |
|---|---|---|
| 199 | An EAPI 5 ebuild that calls `dohtml` cannot be installed (not filed: Portuale's owner leaves it out of scope) | `g28_bin` |
| 200 | `--keep-going y`, `--jobs y`, `--root-deps rdeps`, `-av n` read the value as a package, also from `EMERGE_DEFAULT_OPTS` | `g25_optarg` |
| 201 | `--keep-going=y` and `=n` are refused as not implemented | `g25_eqy` |
| 202 | Abbreviated long options (`--pret`) and `-D2` are rejected | `g25_args` |
| 203 | `--deselect 'dev-libs/*'` is an invalid atom | `g25_removal` |
| 204 | `--keep-going`: a `pkg_pretend` failure still stops the whole run | `g26_pretend` |
| 205 | `--resume --keep-going` ignores `--keep-going` | `g26_resume2` |
| 206 | `emaint --check cleanconfmem` and `all` fail on the empty file both programs write after an install | `g28_emaint` |
| 207 | `portageq best_visible` and `match` reject a name without category | `g28_portageq` |
| 208 | In another ROOT `sys-apps/portage` is never removed, yet counted in "Number to remove" | `g25_depclean` |
| 209 | `conf-update.d` hooks are never run | `g28_dispatch` |
| 210 | `dispatch-conf FILE` finds nothing (declared) | `g28_dispatch` |
| 211 | `dispatch-conf` exits 1 with nothing pending (declared) | `g28_dispatch` |

### What the plan and its problems say

| # | Difference | Case |
|---|---|---|
| 212 | An installed parent needs `l[-x]`, a new one `l[x]`: "no ebuilds to satisfy", and the installed parent is not named | `g27_solver2` |
| 213 | The plan shows `USE="x -z"` while asking to enable `z x` | `g27_plan_use` |
| 214 | Autounmask also asks for a USE change that nothing needs (`=dev-libs/l-1 x`) | `g27_solve` |
| 215 | `\|\| ( masked cyclic )`: only the mask is reported, not the cycle or the other arm | `g27_cycle` |
| 216 | In a version-and-USE conflict the installed parent's `[-x]` is not printed | `g27_solver2` |
| 217 | A failing `:=` plan shows the installed instance as `rS`, in a new slot | `g27_solve` |
| 218 | `-p` does not print the fetch instructions of a fetch-restricted package | `g27_nofetch` |
| 219 | `-pq --columns` prints full `[ebuild ]` rows | `g27_list` |

### Missing or wrong information

| # | Difference | Case |
|---|---|---|
| 220 | Search marks `[ Masked ]` from amd64 keywords only: package.mask, testing and licence masks look available (declared) | `g25_search_amd64` |
| 221 | Search reports a masked version as the latest available (declared) | `g25_search_amd64` |
| 222 | `--search @category/` finds nothing | `g25_search` |
| 223 | Withdrawn: the missing arch flag in `--info` came from the test profile, which lacked `USE_EXPAND_UNPREFIXED`; with it the two print the same | `g25_info` |
| 224 | `--list-sets` lacks `nginx-modules-rebuild` and `ocaml-rebuild` | `g25_pretendact` |
| 225 | `--depclean --ask` answered no prints "Number removed" | `g25_ask` |
| 226 | `emerge --config name:slot` finds no package and exits 0 | `g25_askno` |
| 227 | A failed `pkg_config` is reported with an empty repository (`pkg::`) | `g25_ask` |
| 228 | `PORTAGE_NICENESS`, `PORTAGE_IONICE_COMMAND` and `PORTAGE_SCHEDULING_POLICY` in make.conf are ignored | `g25_sched` |
| 229 | No `emerge.log`: genlop, qlop and history or time estimates see nothing | `g26_log` |
| 230 | `--resume` builds no binary package, with `FEATURES=buildpkg` or `--buildpkg` | `g26_resume_buildpkg` |
| 231 | The resume list keeps no `--jobs`, `--keep-going` or `--buildpkg`: a resumed `-j3` run is serial | `g26_resume3` |
| 232 | A `pkg_preinst` failure says "Failed to emerge" | `g26_pretend` |
| 233 | `--jobs` with a failed dependency prints `emerge: emerge:` | `g26_resume3` |
| 234 | `portageq pquery` ignores a USE dependency | `g28_portageq` |
| 235 | `portageq pquery --help` is an invalid atom; `--help` gives no arguments | `g28_portageq` |

### Better, open or not run

- Open (declared, refused with a message): `--autounmask-write`, `--select`, `--alert`, `--root`,
  `--config-root`, `--sysroot`, `--usepkg-exclude-live`, `--quiet-repo-display`,
  `--jobs-tmpdir-require-free-gb` and other options.
- Open: the `>>> Jobs:` line has no load average; search shows no size; `--tree` indents differently below
  installed packages; `--depclean @selected` words the refusal differently; `emaint` lacks `movebin`,
  `moveinst`, `revisions`, `vdb` and `--version`; no `glsa-check`, `egencache`, `regenworld`,
  `fixpackages`, `archive-conf`, `clean_locks`, `emerge-webrsync` or `gpkg-sign`; `--sync` goes to
  `emaint sync` (not compared).
- Better: `--search '%('` and `pquery --repo` with an unknown name give a message, not a traceback.
- Not run: signals, interactive packages under `--jobs`, parallel fetch, self-update of `sys-apps/portage`,
  the slot-collision suggestions, soname conflicts, interactive `dispatch-conf`, `etc-update` against
  Portage, package sync, news and global updates at start.

## Rerun on `backlog/atlas-1225-review`

2026-12-28. Portage `327efffc9`, Portuale `310855b10`, release build. All 234 rows,
run in eight parallel parts split by script. `run.py` says 215 gone, 12 present, 7 unclear.
The 19 not gone were read by hand:

| Rows | Reading |
|---|---|
| 5, 51, 93, 106, 154, 158, 193 (unclear) | Fixed: Portuale now refuses, and the check needs a successful run. In 158 Portage still installs the unsigned package |
| 59, 111, 119, 176 (present) | Fixed: the check matches text or a status that the fix keeps. 119: the outside link loses its setuid bit; Portage refuses the removal |
| 20, 84, 172 (present) | Kept by decision: #1232, #1290, #1377 |
| 43, 55, 91, 195, 199 (present) | Never filed |

Row 190 reads gone but is only partly fixed. Under `umask 077` the ebuild copy is now 0644,
but its directory and `/var/db/pkg` are 0700, and `CONTENTS`, a new `/etc/profile.env` and
`world` are 0600: other users still cannot read them. Portage sets `umask(0o22)` at start
(`lib/_emerge/main.py:1389`); Portuale does not. Case `g23_env`, run 4.

No run changed between success and failure against an earlier full run of the same day
(1665 runs, 12:35; its Portuale commit was not recorded). No panic.

Atlas, against the database built from `db039e29a`: Portage functions with a counterpart
1054 -> 1090 of 4373; functions with 40 or more forks in Rust 10 -> 6.

## Rerun on `main`

2026-12-28. Portage `327efffc9`, Portuale `190859137`: the review branch above, merged, plus
`f4c0258ec` (an update is no longer held for a package `--depclean` would remove). All 234 rows
give the same states as on `310855b10`. Of 1665 recorded runs, compared on success, planned
packages and merged files, one differs: the checksum of one file in `g23_qa`, run 0.
#1471 (umask 077) is still open and still reproduces.

## Rerun on `main` after #1519-#1522

2026-12-31. Portage `327efffc9`, Portuale `0bbca5196`, release build. Portuale `190859137`
was rebuilt and run on the same host for comparison. All 234 rows give the same states on
both: 215 gone, 12 present, 7 unclear, read as above. Of 1665 recorded runs, none differs
in success or planned packages.

- #1471 is fixed (`13ae57c91`): under `umask 077` the package database is 0755 and `world`
  0644, as with Portage (`g23_env`, runs 4 and 5). Row 190 is now fixed in full.
- The other differences between the two builds in text and file contents are random names,
  ports, temporary paths and download speeds.

New case `g29_rebuild_options` compares the changed-deps report, the rebuild options and a
held update, with both Portuale solvers. It is not in `run.py`.

Fixed since `190859137`:

- `-D` without `--update`, with `--changed-deps`, `--changed-slot` or `--newrepo`, planned a
  masked or keyword-masked ebuild. Portage does not; Portuale now does not either.
- Under `--solver=pubgrub` the changed-deps report was empty and the three rebuild options
  were ignored in the binary cases that need a rebuild. Both now behave as the default solver.
- A held update was told two or three times; it is now told once.

Where Portuale still differs from Portage (none of these is new):

| Difference | Reading |
|---|---|
| `--changed-deps-report=y` prints the report although `--dynamic-deps` is on by default; Portage prints it only with `--dynamic-deps=n` | Extra information, open call |

Corrected 2026-12-31: this table also listed two `--changed-slot` differences (a masked
installed version under `--deep`, and `--usepkg` or `--usepkgonly`). Both came from the case,
which passed `"y"` to the playground, so Portage ran without the option. With `True` both
programs plan the same packages in all 70 runs of `g29`.
