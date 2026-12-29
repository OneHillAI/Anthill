#!/usr/bin/env bash
# ASDD merge reviewer, PUBLISH step. Sets the `asdd/merge-review` commit status and keeps ONE comment on the PR
# up to date with the verdict. Reads only the merge-review artifact (data). The comment is a fixed template:
# the verdict, the deterministic reasons, and the model's one-sentence reason shown as quoted text. It never
# merges, approves or changes labels.
#
# Env: GH_TOKEN, REPO. Usage: post-merge-review.sh <merge.json>
set -euo pipefail
ART="${1:?usage: post-merge-review.sh <merge.json>}"
: "${GH_TOKEN:?}"; : "${REPO:?}"

jq -e '.schema=="asdd/merge-review/v0.1" and (.pr_number|type=="number")' "$ART" >/dev/null \
  || { echo "merge review: artifact failed the schema check" >&2; exit 1; }
SHA="$(jq -r '.head_sha' "$ART")"
[[ "$SHA" =~ ^[0-9a-f]{7,40}$ ]] || { echo "merge review: invalid head_sha" >&2; exit 1; }
PR="$(jq -r '.pr_number' "$ART")"
verdict="$(jq -r '.verdict' "$ART")"

case "$verdict" in
  block)              state="failure"; desc="Merge review: blocked; see the comment." ;;
  human-approve)      state="success"; desc="Merge review: gates clear; a named human approves and merges." ;;
  autonomous-approve) state="success"; desc="Merge review: eligible for autonomous merge (declared class)." ;;
  waiting)            state="pending"; desc="Merge review: waiting for required checks." ;;
  *) echo "merge review: unknown verdict" >&2; exit 1 ;;
esac
jq -n --arg s "$state" --arg d "$desc" '{state:$s, context:"asdd/merge-review", description:$d}' \
  | gh api --method POST "repos/$REPO/statuses/$SHA" --input - >/dev/null
echo "merge review: PR #$PR $verdict ($state)"

[ "$verdict" = "waiting" ] && exit 0

marker="<!-- asdd-merge-review -->"
body="$(jq -r --arg m "$marker" '
  ("**ASDD merge review** (verdict: `" + .verdict + "`, head `" + (.head_sha[0:7]) + "`)\n\n"
   + "> Produced by an automated agent under human direction. Advisory: it never merges or approves.\n\n"
   + ([.reasons[] | "- " + gsub("[<>`]"; "")] | join("\n"))
   + (if .model then "\n\nModel check (`" + .model.verdict + "`): " + (.model.reason | gsub("[<>`\n\\[\\]()]"; " ")) else "" end)
   + "\n\n" + $m)' "$ART")"

existing="$(gh api "repos/$REPO/issues/$PR/comments?per_page=100" --jq "[.[] | select(.user.login == \"github-actions[bot]\" and (.body | contains(\"$marker\")))][0].id // empty")"
if [ -n "$existing" ]; then
  jq -n --arg b "$body" '{body:$b}' | gh api --method PATCH "repos/$REPO/issues/comments/$existing" --input - >/dev/null
else
  jq -n --arg b "$body" '{body:$b}' | gh api --method POST "repos/$REPO/issues/$PR/comments" --input - >/dev/null
fi
