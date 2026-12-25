## What this PR does

<!-- One or two sentences. Link the issue: Closes #NN -->

## Type

- [ ] Code (backend / frontend / infrastructure)
- [ ] Research data (`research/`)
- [ ] Docs / ADR

## Definition of done

- [ ] Meets the requirement in the linked issue
- [ ] Inputs are validated and errors are handled
- [ ] Tests added or updated, and they pass locally
- [ ] Security and privacy implications considered (no answers logged, no secrets committed)
- [ ] Docs updated where behaviour or structure changed
- [ ] I can explain how this works without notes

## Research data only (ADR 0002)

- [ ] Every new or changed condition, amount and date has a tier-1 source in `research/sources.yaml`
- [ ] Each condition says whether it is an official condition or an interpretation
- [ ] No blanks: missing values use `not_researched` / `unknown` (with a question) / `not_stated` / `not_applicable` (ADR 0004)
- [ ] No published version file was edited, except to archive it. Corrections are a new version file
- [ ] Every fact has a locator and a short verbatim quote
- [ ] **Claude's two checks:** first on ____, second on ____ (at least 24 hours later); quotes still match (ADR 0005)

Judgements made (unreachable sources, `interpretation` facts, tier-2/3-only facts, changed or conflicting figures, `unknown`s):

- <!-- SRC-ID / fact — what was decided and why -->

- [ ] **Verification** (ADR 0010): each version set to `verified` has a `verification` block with its judgements. Leave unticked if nothing was verified; the PR can still merge as unverified research
- [ ] `published` was set only on the owner's own chat message, copied into the `publication` block (ADR 0006)
- [ ] `python backend/scripts/validate_research.py` passes (CI: `validate-research`)

## Status after merge

<!-- Designed / Implemented / Tested / Verified with official data / Deployed -->
