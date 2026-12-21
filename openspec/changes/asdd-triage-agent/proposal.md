# ASDD triage agent: label new issues from the allow-list

Spec: the agent's fixed prompt and contract are `.github/asdd/agents/triage.md`, copied unchanged from
OneHillAI/ASDD (`agents/triage.md`). The process page `docs/asdd-anthill-process.md` lists it.

## Why

New issues arrive without labels and wait for the maintainer to sort them. ASDD specifies a triage agent for
this and `.asdd.yml` already carries its allow-list (`triage_labels`), but no workflow runs it. It is one of the
three ASDD agents the founder asked to install (triage, merge reviewer, impact reviewer).

## What changes

- `.github/workflows/asdd-triage.yml` (analysis, read-only): on an issue opened by a person, the issue text
  is written to files, fenced as untrusted data, and a model picks up to three labels from `triage_labels`.
  The output is a `asdd/triage/v0.1` artifact. The only secret is the model key.
- `.github/workflows/asdd-triage-publish.yml` (publish, `issues: write`): never reads the issue text. It
  authorises each action through `policy-check.sh`, cuts the labels down to the allow-list again, applies
  them, and posts at most one fixed note: a security routing note pointing to SECURITY.md, or a first-issue
  welcome. Both are marked as automated. Nothing the model writes is posted.
- `.github/asdd/run-triage.sh`, `.github/asdd/apply-triage.sh`, and `policy-check.sh` accepting the triage
  artifact (one action per label plus one note, under the existing rate limit).
- Without a model endpoint it is a labelled dry run that applies nothing.

## Guardrails

Untrusted input is data (STANDARD 3.1); read-only analysis, write scope only in the publish job (3.2, 3.4);
a fixed allow-list of actions through the policy decision point (3.3, 3.5); rate-limited (3.6). It never
closes, assigns, prioritises or speaks for the maintainer. Bots' issues are skipped.
