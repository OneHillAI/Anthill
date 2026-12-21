#!/usr/bin/env bash
# ASDD - triage agent, PUBLISH half. Applies a triage artifact (asdd/triage/v0.1) to its issue.
#
# Never reads the issue text. It trusts nothing in the artifact beyond its shape: labels are cut down to the
# `triage_labels` allow-list in .asdd.yml again here, and the only comments are the fixed texts below
# (disclosed as automated). A dry-run artifact applies nothing. Every action is authorised by the policy
# decision point (policy-check.sh) in the workflow before this runs.
#
# Env: GH_TOKEN, REPO. Usage: apply-triage.sh <triage.json>
set -euo pipefail

ART="${1:?usage: apply-triage.sh <triage.json>}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
: "${REPO:?REPO not set}"

jq -e '.schema=="asdd/triage/v0.1" and (.issue_number|type=="number")' "$ART" >/dev/null \
  || { echo "asdd triage: artifact failed the schema check" >&2; exit 1; }
n="$(jq -r '.issue_number' "$ART")"
mode="$(jq -r '.mode' "$ART")"
if [ "$mode" = "dry-run" ]; then
  echo "asdd triage: dry-run artifact for #$n; nothing applied"
  exit 0
fi

allowed_json="$(sed -n '/^triage_labels:/,/^[^[:space:]-]/p' "$ROOT/.asdd.yml" \
  | sed -n 's/^[[:space:]]*-[[:space:]]*"\{0,1\}\([^"]*\)"\{0,1\}[[:space:]]*$/\1/p' | jq -R . | jq -sc .)"
labels="$(jq -c --argjson a "$allowed_json" '[.labels[]? | select(type=="string") | select(. as $x | $a | index($x))] | unique | .[0:3]' "$ART")"

if [ "$labels" != "[]" ]; then
  jq -n --argjson l "$labels" '{labels:$l}' \
    | gh api --method POST "repos/$REPO/issues/$n/labels" --input - >/dev/null
  echo "asdd triage: #$n labelled $labels"
fi

comment=""
if [ "$(jq -r '.security' "$ART")" = "true" ]; then
  comment="This issue may describe a security problem. Please do not post exploit details here: report it privately as described in [SECURITY.md](https://github.com/$REPO/blob/main/SECURITY.md), and a maintainer will follow up."
elif [ "$(jq -r '.welcome' "$ART")" = "true" ]; then
  comment="Thank you for opening your first issue here. A maintainer will look at it. [CONTRIBUTING.md](https://github.com/$REPO/blob/main/CONTRIBUTING.md) explains how issues and pull requests are handled."
fi
if [ -n "$comment" ]; then
  body="$comment

<sub>Posted by the ASDD triage agent (automated). It only adds labels from a fixed list; a maintainer decides everything else.</sub>"
  jq -n --arg b "$body" '{body:$b}' | gh api --method POST "repos/$REPO/issues/$n/comments" --input - >/dev/null
  echo "asdd triage: #$n fixed note posted"
fi
