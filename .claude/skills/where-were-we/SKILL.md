---
name: where-were-we
description: Status check for ml-serving-platform at the start of a session or after a break, reboot or resume. Reports what is done, what is in progress, whether MLflow and the kind cluster are running, and the next step. Use it whenever the developer asks "where were we", "where are we", "what's next", "what's the status", "remind me what we were doing", or opens a session with no clear task, even if they don't name the skill.
---

# Where were we

The developer works on this project in short sessions, about 10 hours a week, often after a reboot or from a resumed conversation. They want to pick up the thread in one read, without re-deriving the state themselves.

## 1. Collect the facts

Run the bundled script from the repository root. It is read-only:

```bash
bash .claude/skills/where-were-we/scripts/status.sh
```

It reports git (branch, uncommitted changes, recent commits), the last pull requests and their CI result, the ROADMAP status column, open entries in the mistake log, the project's containers, MLflow (health and registered models with aliases), the kind cluster, and free RAM and disk.

Then add what the script cannot see:
- **The conversation.** If earlier turns exist, find the last open question the developer has not answered and the last step you proposed. That is usually the real "where we were". In a fresh session there is none: say so, and work from the repository.
- **The current milestone** in `ROADMAP.md`: read its bullets and "Done when" line, and compare them with what is merged.
- **Other sessions.** If the script flags commits with a Claude session link that this conversation did not make, another session did the work. Say so, and suggest continuing in only one session so two don't edit the same files.

## 2. Things that go wrong after a break

These have happened in this project. Check for them and give the fix as a ready command:

| Symptom | Cause | Fix |
|---|---|---|
| MLflow container `Exited` | it has no restart policy, so it stays down after a reboot | `docker compose -f infra/mlflow/compose.yaml up -d --wait` |
| kind node running when not needed | Docker restarts it after a reboot | `docker stop ml-serving-control-plane` frees about 0.7 GB, and nothing inside is lost |
| Files you promised earlier are gone | the scratchpad is cleared on reboot | rewrite them from the conversation, or say they are lost |
| `kubectl` prints nothing in your shell | snap's kubectl and a redirected stdout | pipe it through `cat`. Only your shell is affected, not the developer's terminal |
| A branch shows `[gone]` | its PR was merged and the remote branch deleted | `git branch -D <branch>` |

## 3. Report

Keep it short enough to read in one go. Use this structure, and leave out a section that has nothing in it:

```markdown
**<Milestone, one line: e.g. "M0 is nearly done: only SegFormer is left.">**

**Done**: merged since the milestone started, as a short list with PR numbers.
**In progress**: current branch, and what is on it (or "no changes yet").
**Environment**: only what needs action, each with its fix command.
**Next step**: the one next step, with the commands to start it.
**Open question**: the developer's pending decision, if any, phrased so it can be answered without scrolling back.
```

Label anything you did not check directly, such as an inference from the conversation rather than the repository. The developer asks for this: they want to know what is verified.

Don't start the next step. This skill only reports. Writing files, starting services or switching branches each need the developer's OK, as CLAUDE.md requires.
