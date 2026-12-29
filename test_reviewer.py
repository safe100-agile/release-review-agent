"""Checks how Claude's verdicts are combined with the fact check. Makes no API call."""
from pathlib import Path

from fact_checker import check
from reviewer import combine, questions_for


def facts_for(name):
    return check(Path(f"{name} Release Pack.md").read_text(encoding="utf-8"))


def answers(facts, **changes):
    out = {r: {"verdict": "PASS", "reason": "ok", "sources": []} for r in questions_for(facts)}
    for key, verdict in changes.items():
        out[key.lstrip("r")]["verdict"] = verdict
    return out


one, two = facts_for("CT-001"), facts_for("CT-002")
cases = [
    ("All evidence good", combine(two, answers(two)), "GO", []),
    ("Weak fairness evidence", combine(two, answers(two, r7="FAIL", r5="FAIL")), "HOLD", ["7"]),
    ("Unclear on a hold rule", combine(two, answers(two, r11="UNCLEAR")), "HOLD", ["11"]),
    ("Concern on a non-hold rule", combine(two, answers(two, r5="FAIL")), "GO WITH CONDITIONS", []),
    ("Claude cannot clear a code failure", combine(one, answers(one)), "HOLD", ["7", "8"]),
]
bad = 0
for name, result, rec, holds in cases:
    ok = (result["recommendation"], result["hold_rules"]) == (rec, holds)
    bad += not ok
    print("OK  " if ok else "BAD ", name, "|", result["recommendation"], result["hold_rules"])
print(f"{len(cases)-bad} of {len(cases)} cases correct")
