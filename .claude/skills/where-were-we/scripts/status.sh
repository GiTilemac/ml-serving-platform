#!/usr/bin/env bash
# Read-only snapshot of the project and its local services. Changes nothing.
cd "$(git rev-parse --show-toplevel)" || exit 1

section() { printf '\n=== %s\n' "$1"; }

section "git"
git fetch -q --prune 2>/dev/null || echo "(fetch failed: offline?)"
git status -sb
git log --oneline -5
for c in $(git rev-list -5 HEAD); do
  git log -1 --format=%B "$c" | grep -q 'claude\.ai/code/session' &&
    echo "agent commit: $(git log -1 --format='%h %s' "$c")"
done
git branch -vv | grep ': gone]' && echo "(local branches whose remote was deleted: merged, safe to delete with -D)"

section "pull requests"
gh pr list --state all --limit 5 \
  --json number,state,title,headRefName,statusCheckRollup \
  -q '.[] | "#\(.number) \(.state) \(.headRefName) | \(.title) | CI: \([.statusCheckRollup[]?.conclusion] | join(",") | if . == "" then "-" else . end)"' \
  2>&1

section "roadmap"
grep -E '^\| M[0-9]|^\| \(opt' ROADMAP.md

section "mistake log: open entries"
grep -c 'Status: proposed' agent-mistakes.md

section "containers"
# State, not Status: Status can show "Up Less than a second" after a clock change
docker ps -a --filter name=ml-serving --format '{{.Names}}: {{.State}}'

section "mlflow (localhost:5000)"
if curl -sf -m 3 localhost:5000/health >/dev/null; then
  curl -s -m 5 localhost:5000/api/2.0/mlflow/registered-models/search | python3 -I -c '
import json, sys
models = json.load(sys.stdin).get("registered_models", [])
print("up;", len(models), "registered model(s)")
for m in models:
    aliases = ", ".join(f"{a["alias"]}=v{a["version"]}" for a in m.get("aliases", []))
    print(f"  {m["name"]}: {aliases or "no aliases"}")'
else
  echo "DOWN"
fi

section "kind cluster"
kind get clusters 2>&1
# snap's kubectl prints nothing when stdout is not a terminal or pipe; piping through cat fixes it
kubectl --context kind-ml-serving get nodes --request-timeout=5s 2>&1 | cat

section "resources"
free -h | awk 'NR==2 {print "RAM available: " $7 " of " $2}'
df -h / | awk 'NR==2 {print "disk free: " $4 " (" $5 " used)"}'
