# Agent mistake log

Mistakes Claude made in the planning chat (the "Job Search" Claude project) and in this repository. One log for now; it may move or be split to other projects later.

Reviewed by the developer. Status: proposed → accepted (state where the fix went) or rejected (state why).

## 2026-12-02: "Domain checks" label used for non-domain checks
- What happened: when adding the harness sections, Claude put "Domain checks" on the checks in all four projects. In ml-serving-platform, those checks enforce the platform's own design rules and infrastructure safety (model-agnostic serving, Kubernetes policy, promotion rule, cloud safety). They don't encode knowledge of an application domain, so the label overstated what they are.
- How it was caught: developer review (the developer asked why the word "domain" was used, and Claude's own explanation showed it didn't fit P2).
- Root cause: Claude reused the term from the earlier discussion of "domain-specific harness engineering" across all projects without checking it fit each one.
- Fix applied: ml-serving-platform CLAUDE.md and ROADMAP.md now say "Project-specific checks". The other three projects keep "Domain checks".
- Proposed permanent fix: a rule for the planning context: "Call a check a 'domain check' only when it encodes knowledge of the application field (driving data, medical imaging, geospatial data). Call checks of a project's own design rules or infrastructure 'project-specific checks'."
- Status: rejected (developer chose not to add the rule)

## 2026-12-02: M0 plan delivered all at once
- What happened: asked for an M0 plan covering five topics, Claude gave all five plus five open questions in one long reply.
- How it was caught: developer review
- Root cause: no rule on pacing; Claude optimised for completeness over reviewability.
- Proposed permanent fix: rule for CLAUDE.md: "For multi-part plans, present one topic at a time and wait for the developer's response before the next."
- Status: proposed

## 2026-12-03: Claimed `pre-commit run --all-files` checks every hook against the whole repo
- What happened: Claude said `run --all-files` checks the whole repo; the gitleaks hook only scans staged changes (`gitleaks git --pre-commit --staged`), so its "Passed" covered nothing.
- How it was caught: Claude, while reading the hook definition to design CI. Fix applied: CI runs a separate full-history gitleaks scan.
- Root cause: assumed hook behaviour from the pre-commit default instead of reading the hook's `entry`.
- Proposed permanent fix: rule for CLAUDE.md: "Before explaining what a hook or CI step checks, read its definition (entry, args, pass_filenames)."
- Status: proposed
- Seen again: 2026-12-07, `check-added-large-files` also checks only staged files by default, so it did nothing in CI. Fix applied: `--enforce-all`.
