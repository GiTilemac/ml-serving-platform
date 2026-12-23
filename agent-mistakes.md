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

## 2026-12-23: Check command would have discarded the developer's uncommitted edit
- What happened: a read-only check of `ci.yaml` ended with `git checkout -- .github/workflows/ci.yaml`, which would have reverted the developer's uncommitted changes.
- How it was caught: runtime (Claude Code auto-mode classifier blocked the command)
- Root cause: added a "clean up after myself" revert without checking `git status` for the developer's own edits.
- Proposed permanent fix: rule for CLAUDE.md: "Never run `git checkout --`, `git restore` or `git stash` on files with uncommitted changes unless the developer asks."
- Status: proposed

## 2026-12-23: Overstated what `cancel-in-progress: false` guarantees
- What happened: said that with `cancel-in-progress: false` on `main`, "every merged commit gets a full result". A concurrency group holds at most one running and one pending run, so a newer pending run cancels the older pending one (three quick merges: the middle run never runs).
- How it was caught: self-correction while answering a follow-up question
- Root cause: described a GitHub Actions setting from memory and left out its edge case. Related to the 2026-12-03 entry (tool behaviour stated without reading its definition).
- Proposed permanent fix: rule for CLAUDE.md: "Before stating what a GitHub Actions setting guarantees, check its edge cases in GitHub's docs."
- Status: proposed

## 2026-12-23: Recommended a version check without looking at real versions
- What happened: recommended a startup check comparing the model's requirements.txt with installed packages. Only later, gathering data for an explanation, found that installed torch reports `2.15.0+cpu` while the requirement says `2.15.0`, so a plain comparison gives a false mismatch.
- How it was caught: developer review (asked for more background)
- Root cause: the global two-sources rule was applied when explaining, not when recommending. The milestone-end sources-of-truth sweep and the CI integration test would catch it too, but only after the check was written.
- Proposed permanent fix: rule for CLAUDE.md: "Before recommending logic that compares or parses values from two sources, print a real example of each side and show it in the recommendation."
- Status: proposed

## 2026-12-23: Weighed body vs header for model info without checking prior art
- What happened: asked whether model-server should report the model name and version in the response body or a header, recommended the body, then the header, then the body again, before noticing that the Open Inference Protocol (KServe, Triton) uses the body.
- How it was caught: developer review (asked what standard practice is)
- Root cause: compared the options in the abstract instead of starting from what established serving systems do.
- Proposed permanent fix: rule "Start from prior art" in the global CLAUDE.md, generalized beyond API design to any design choice.
- Status: accepted (global `~/.claude/CLAUDE.md`, "Start from prior art", 2026-12-23)
