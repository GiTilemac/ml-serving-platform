# Agent mistake log: planning chat

Mistakes Claude made while planning the learning projects in the "Job Search" Claude project. Each repository keeps its own log in `docs/agent-mistakes.md`; this file covers the planning chat, which can't write to the repositories.

Reviewed by the developer. Status: proposed → accepted (state where the fix went) or rejected (state why).

## 2026-12-02: "Domain checks" label used for non-domain checks
- What happened: when adding the harness sections, Claude put "Domain checks" on the checks in all four projects. In ml-serving-platform, those checks enforce the platform's own design rules and infrastructure safety (model-agnostic serving, Kubernetes policy, promotion rule, cloud safety). They don't encode knowledge of an application domain, so the label overstated what they are.
- How it was caught: developer review (the developer asked why the word "domain" was used, and Claude's own explanation showed it didn't fit P2).
- Root cause: Claude reused the term from the earlier discussion of "domain-specific harness engineering" across all projects without checking it fit each one.
- Fix applied: ml-serving-platform CLAUDE.md and ROADMAP.md now say "Project-specific checks". The other three projects keep "Domain checks".
- Proposed permanent fix: a rule for the planning context: "Call a check a 'domain check' only when it encodes knowledge of the application field (driving data, medical imaging, geospatial data). Call checks of a project's own design rules or infrastructure 'project-specific checks'."
- Status: rejected (developer chose not to add the rule)
