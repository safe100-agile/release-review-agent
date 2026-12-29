"""Release Review Agent, part 1: fact checker.

Reads one release pack and applies the rules that need facts, not judgement.
It recommends only. It never approves a release.

Usage: python3 fact_checker.py "CT-001 Release Pack.md"
"""
import json, re, sys
from pathlib import Path

RULES = json.loads((Path(__file__).parent / "rules.json").read_text())["rules"]


# ---------- Reading the pack ----------
def split_documents(text):
    """Return {title: (label, body)}. The part before Document 1 is the cover."""
    parts = re.split(r"^## (Document \d+): (.+)$", text, flags=re.M)
    docs = {"cover": ("Cover page", parts[0])}
    for i in range(1, len(parts), 3):
        docs[parts[i + 1].strip().lower()] = (parts[i], parts[i + 2])
    return docs

def field(body, name):
    """Value of a '**Name:** value' line, a '- **Name:** value' line or a table row."""
    n = re.escape(name)
    m = (re.search(rf"\*\*{n}:\*\*[ \t]*(\S.*)", body)
         or re.search(rf"^\|\s*{n}\s*\|\s*(.+?)\s*\|\s*$", body, re.M))
    return m.group(1).replace("*", "").strip() if m else None

def rows(body):
    out = []
    for line in body.splitlines():
        if line.startswith("|") and not re.match(r"^\|[\s\-|]+\|$", line):
            out.append([c.strip() for c in line.strip().strip("|").split("|")])
    return out[1:]

def version(value):
    m = re.search(r"\d+(?:\.\d+)+", value or "")
    return m.group(0) if m else None


# ---------- Checking ----------
def check(text):
    docs = split_documents(text)
    def doc(title):
        return docs.get(title, (f"{title.capitalize()} (missing)", ""))

    cover = doc("cover")[1]
    d_case, case = doc("business case")
    d_risk, risk = doc("risk assessment")
    d_req, req = doc("requirements and acceptance criteria")
    d_data, data = doc("data approval")
    d_test, test = doc("test report")
    d_appr, appr = doc("model approval record")
    d_log, log = doc("change log")
    d_roll, roll = doc("override and rollback plan")
    d_mon, mon = doc("monitoring and incident plan")
    d_chk, chk = doc("team readiness checklist")
    d_sec, sec = doc("security test report")

    result = {}
    def put(rule, ok, reason, *sources):
        result[rule] = {"status": "PASS" if ok else "FAIL", "reason": reason, "sources": list(sources)}

    # 1 owner
    owner = field(case, "Business owner")
    put("1", owner, f"Owner: {owner.split('.')[0]}" if owner else "No business owner is named.", d_case)

    # 2 risk level; an unknown level is treated as HIGH, the safest assumption
    level = (field(risk, "Risk level") or "").upper()
    known = level in ("LOW", "MEDIUM", "HIGH")
    put("2", known, f"Risk level: {level}" if known else "No valid risk level. Treated as HIGH.", d_risk)
    level = level if known else "HIGH"

    # 4 every criterion has a passed test
    criteria = {r[0]: r[1] for r in rows(req) if re.fullmatch(r"AC\d+", r[0])}
    results = {r[0]: r[-1].lower() for r in rows(test) if re.fullmatch(r"AC\d+", r[0])}
    untested = [c for c in criteria if c not in results]
    failed = [c for c in criteria if c in results and results[c] != "pass"]
    why = []
    if not criteria: why.append("No acceptance criteria found.")
    if untested: why.append(f"No test result for {', '.join(untested)}.")
    if failed: why.append(f"Not passed: {', '.join(failed)}.")
    put("4", not why, " ".join(why) or f"All {len(criteria)} criteria have a passed test.", d_req, d_test)

    # 6 data approval
    by, on = field(data, "Approved by"), field(data, "Approved")
    put("6", by and on, f"Approved by {by} on {on}." if by and on else "Data approval is missing or incomplete.", d_data)

    # 7 fairness
    if level in RULES["7"]["applies_to"]:
        fair = [c for c, t in criteria.items() if re.search(r"fairness|between customer groups", t, re.I)]
        bad = [c for c in fair if results.get(c) != "pass"]
        if not fair: put("7", False, "No fairness criterion is defined.", d_req)
        elif bad: put("7", False, f"Fairness criterion {', '.join(bad)} has no passed test.", d_req, d_test)
        else: put("7", True, f"Fairness criterion {', '.join(fair)} has a passed test.", d_req, d_test)
    else:
        result["7"] = {"status": "NOT NEEDED", "reason": f"Not required for {level} risk.", "sources": []}

    # 8 versions
    release = version(field(cover, "Model version in this release"))
    approved = version(field(appr, "Version approved"))
    tested = version(field(test, "Model version tested"))
    latest = [r for r in rows(log) if len(r) > 1]
    logged = version(latest[-1][1]) if latest else None
    why = []
    if not release: why.append("Release version is not stated.")
    if not approved: why.append("Approved version is not stated.")
    if release and approved and release != approved:
        why.append(f"Release contains version {release}, but the approval covers {approved}.")
    if release and tested != release:
        why.append(f"Tests were run on version {tested or 'not stated'}.")
    if release and logged and logged != release:
        why.append(f"The change log ends at version {logged}.")
    put("8", not why, " ".join(why) or f"Version {release} was tested, approved and submitted.",
        "Cover page", d_test, d_appr, d_log)

    # 9 override and rollback plans exist
    absent = [n for n in ("Override", "Rollback", "Rehearsal") if not field(roll, n)]
    put("9", not absent, f"Missing: {', '.join(absent).lower()}." if absent
        else "Override, rollback and rehearsal are recorded.", d_roll)

    # 10 monitoring
    inc = field(mon, "Incident owner")
    ok = inc and rows(mon)
    put("10", ok, f"Incident owner: {inc.split('.')[0]}" if ok else "Monitoring measures or incident owner missing.", d_mon)

    # 11 security
    findings = {r[0].lower(): r[-1] for r in rows(sec)}
    if not all(str(findings.get(s, "")).isdigit() for s in ("critical", "high")):
        put("11", False, "No usable security test result.", d_sec)
    else:
        n = int(findings["critical"]) + int(findings["high"])
        put("11", n == 0, f"{n} critical or high finding(s) still open." if n
            else "No critical or high finding is open.", d_sec)

    for r, spec in RULES.items():
        if spec.get("judgement"):
            result[r] = {"status": "PENDING", "reason": "Needs judgement. Claude will review this in part 2.", "sources": []}

    # Does the team's checklist claim something the evidence does not support?
    claims = {r[0]: (r[1], r[2]) for r in rows(chk) if len(r) >= 3}
    conflicts = []
    for r, spec in RULES.items():
        ans = claims.get(spec.get("checklist"))
        if ans and ans[0].lower() == "yes" and result[r]["status"] == "FAIL":
            conflicts.append(f'"{spec["checklist"]}: Yes" (points to {ans[1]}), but rule {r} failed.')

    holds = [r for r in RULES if result[r]["status"] == "FAIL" and level in RULES[r]["hold_for"]]
    fails = [r for r in RULES if result[r]["status"] == "FAIL"]
    rec = "HOLD" if holds else ("GAPS FOUND, JUDGEMENT CHECKS PENDING" if fails else "NO FACTUAL GAP, JUDGEMENT CHECKS PENDING")
    return {"release": field(cover, "Release ID"), "feature": field(cover, "Feature"), "risk": level,
            "team_status": field(cover, "Team status"), "recommendation": rec,
            "hold_rules": holds, "results": {r: result[r] for r in RULES}, "conflicts": conflicts,
            "approver": field(cover, "Go-Live Approver")}


def report(r):
    out = [f"# Fact check: {r['release']}", "",
           f"**Feature:** {r['feature']}  ", f"**Risk level:** {r['risk']}  ",
           f"**Team status:** {r['team_status']}  ", f"**Recommendation: {r['recommendation']}**", ""]
    if r["hold_rules"]:
        out += ["## Why hold", ""]
        for k in r["hold_rules"]:
            x = r["results"][k]
            out.append(f"- **{RULES[k]['name']} (rule {k}):** {x['reason']} Source: {', '.join(x['sources'])}.")
        out.append("")
    if r["conflicts"]:
        out += ["## Checklist claims the evidence does not support", ""] + [f"- {c}" for c in r["conflicts"]] + [""]
    out += ["## All rules", "", "| # | Rule | Result | Reason | Source |", "|---|---|---|---|---|"]
    for k, x in r["results"].items():
        out.append(f"| {k} | {RULES[k]['name']} | {x['status']} | {x['reason']} | {', '.join(x['sources']) or '-'} |")
    out += ["", f"**This is a recommendation. {r['approver']} makes the decision.**", ""]
    return "\n".join(out)


if __name__ == "__main__":
    path = Path(sys.argv[1])
    res = check(path.read_text())
    Path(f"{res['release']} Fact Check Report.md").write_text(report(res))
    print(report(res))
