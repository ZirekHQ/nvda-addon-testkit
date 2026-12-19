Closes #<!-- issue number, or remove this line if no issue -->.

## Summary

<!-- 1-3 sentences on what this PR does and why. -->

## Changes

<!-- Concrete list of changes. File paths and line refs help reviewers. -->

## Test plan

- [ ] `pytest` passes (host + spy suites).
- [ ] `ruff check .` / `ruff format --check .` pass.
- [ ] `tests_e2e/` verified on Windows, if this touches the wire protocol or fixtures. <!-- remove if not applicable -->

## Org rules

<!-- See https://github.com/ZirekHQ/.github/blob/main/AGENTS.md. Tick each box, or say why it does not apply. -->

- [ ] Adds nothing derived from eSpeak NG (code, data files, rules or recorded output), except in espeak-ng-oxide or as an edit to the current Kurmanji data in eDeng's `edeng-kmr` that adds no newly derived material.
- [ ] Any new language data names its source and licence.
- [ ] Makes this change in the repository that owns the feature (see `docs/architecture.md` in ZirekHQ/.github).
