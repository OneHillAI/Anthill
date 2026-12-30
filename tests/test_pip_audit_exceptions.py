"""The two dependency audits ignore exactly the same vulnerabilities, each with a written reason.

pr-validation.yml audits a PR; security-audit.yml re-audits main on a schedule. Their comments require the
--ignore-vuln list to be identical, so a vulnerability waved through on PRs is never a surprise failure on main
(or the other way round), and every ignored id is explained next to it.
"""

import re
from pathlib import Path

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"


def _ignored(name):
    text = (WORKFLOWS / name).read_text()
    runs = [line for line in text.splitlines() if "pip-audit --skip-editable" in line]
    assert runs, f"no pip-audit call in {name}"
    return text, sorted(set(re.findall(r"--ignore-vuln\s+(\S+)", "\n".join(runs))))


def test_both_audits_ignore_the_same_vulnerabilities():
    _, pr = _ignored("pr-validation.yml")
    _, main = _ignored("security-audit.yml")
    assert pr == main


def test_every_ignored_vulnerability_has_a_written_reason():
    for name in ("pr-validation.yml", "security-audit.yml"):
        text, ids = _ignored(name)
        comments = "\n".join(line for line in text.splitlines() if line.strip().startswith("#"))
        for vuln in ids:
            assert vuln in comments, f"{vuln} is ignored in {name} without a reason in a comment"
