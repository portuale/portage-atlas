# Bugzilla draft: not submitted

Gentoo Council policy of 2024-04-14 forbids contributing "any content that has been created with the assistance of
Natural Language Processing artificial intelligence tools" (https://wiki.gentoo.org/wiki/Project:Council/AI_policy).
This draft and its reproducer were written by an AI. Do not paste or attach them as they are.

## Fields

- Product: Portage Development
- Component: Core - Dependencies
- Severity: normal
- Summary: emerge --cycle-break=y: dependency added by disabling a USE flag (!flag? ( dep )) is missing from the merge list
- See also: bug 175808, bug 988146
- Attachment: cycle-break-disabled-flag-repro.py

## Description

With --cycle-break=y, when the cycle is broken by turning a USE flag off, a dependency that the disabled flag adds is
not put in the graph. The temporary build is scheduled without it, and the calculation succeeds with no warning.

Affected: sys-apps/portage-3.0.84 and git master (327efffc9). 3.0.83 has no --cycle-break.

### Reproducer (synthetic ebuilds, all EAPI 8)

    media-libs/freetype-1  IUSE="harfbuzz"
                           DEPEND="harfbuzz? ( media-libs/harfbuzz ) !harfbuzz? ( dev-libs/gnutls )"
    media-libs/harfbuzz-1  DEPEND="media-libs/freetype"
    dev-libs/gnutls-1      IUSE="harfbuzz"

    make.conf: USE="harfbuzz"
    Nothing installed.

    emerge --pretend --cycle-break=y media-libs/harfbuzz

The package names only give the cycle a familiar shape; this is not what the real ebuilds depend on.

### Actual result (merge list returned by the resolver, not copied from emerge output)

    [cycle-break] media-libs/freetype-1   (USE=-harfbuzz)
    media-libs/harfbuzz-1
    media-libs/freetype-1

dev-libs/gnutls is not installed and not in the list, although freetype with USE=-harfbuzz depends on it.

### Expected result

Either dev-libs/gnutls is merged before the temporary build of freetype, or this USE change is not used and the
circular dependency is reported.

### Same problem with a USE dependency

With DEPEND="harfbuzz? ( media-libs/harfbuzz ) dev-libs/gnutls[harfbuzz=]" the temporary build needs
dev-libs/gnutls[-harfbuzz], but the list plans dev-libs/gnutls with USE=harfbuzz (from make.conf) and succeeds.

### Controls

- Without the "!harfbuzz? ( ... )" part the list is the same and correct.
- With an unconditional dev-libs/gnutls dependency, gnutls is merged first, correctly.

### Cause

lib/_emerge/depgraph.py, depgraph._cycle_break_candidates:

    # _apply_cycle_break() only drops dependencies, so it
    # cannot add the ones that an enabled flag pulls in.
    if any(state for _flag, state in solution) and self._adds_deps(
        pkg, new_use
    ):
        continue

_adds_deps() is only asked when the change enables a flag. Disabling one can add dependencies too, through !flag?
conditionals and through [flag=] or [!flag=] USE dependencies.

### Possible fix

Ask _adds_deps() for every change:

    -                if any(state for _flag, state in solution) and self._adds_deps(
    -                    pkg, new_use
    -                ):
    +                if self._adds_deps(pkg, new_use):
                         continue

(and reword the comment above it).

Tried on 327efffc9: both failing cases now end with the circular dependency error, both controls are unchanged, and
test_cycle_break.py (resolver and emerge) and test_circular_*.py pass (59 tests). The full test suite was not run.

Trade-off: _adds_deps() does not look at what is installed, so this also rejects a change whose new dependency is
already satisfied. Keeping such plans, or adding the missing dependency to the graph, needs a larger change.

## How it was checked

Resolver only, through ResolverPlayground (in process). The emerge command line was not run on a real system, nothing
was built, so a failing build has not been observed.

## Duplicate search, 2026-12-23

No duplicate found. Searched: Bugzilla quicksearch over all statuses for "cycle-break", "cycle_break" and three
phrasings of the symptom; comments containing "cycle-break" (12 bugs); summaries of the Portage Development bugs
opened since 2026-09-01; comments of bugs 175808 and 988146; GitHub issues and pull requests mentioning "cycle-break"
and comments of pull requests 1733 and 1798. Search again before submitting.
