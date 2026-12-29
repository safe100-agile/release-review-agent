"""Changes one thing at a time in CT-001, then checks CT-002 and CT-003, and confirms the checker reacts correctly."""
import re
from pathlib import Path
from fact_checker import check
base = Path("CT-001 Release Pack.md").read_text()
def sub(t, a, b):
    assert t.count(a) == 1, a
    return t.replace(a, b)
AC5 = "all 25 new claims reached the manual queue | Pass |\n"
clean = sub(base, AC5, AC5 + "| AC6 | Largest difference was 1.8 percentage points | Pass |\n")
clean = sub(clean, "**Model version tested:** 1.2", "**Model version tested:** 1.3")
clean = sub(clean, "**Version approved:** 1.2", "**Version approved:** 1.3")
def drop(t, title): return re.sub(rf"## Document \d+: {title}\n.*?(?=## Document|\Z)", "", t, flags=re.S)
cases = [
 ("CT-001 as submitted", base, {"4","7","8"}, True),
 ("Both gaps fixed", clean, set(), False),
 ("Only fairness missing", sub(clean, "| AC6 | Largest difference was 1.8 percentage points | Pass |\n", ""), {"4","7"}, True),
 ("Only version changed", sub(clean, "**Version approved:** 1.3", "**Version approved:** 1.2"), {"8"}, True),
 ("Fairness test failed", sub(clean, "1.8 percentage points | Pass", "5.1 percentage points | Fail"), {"4","7"}, True),
 ("No business owner", re.sub(r"\*\*Business owner:\*\*.*\n", "", clean), {"1"}, True),
 ("High security finding open", sub(clean, "| High | 1 | 1 | 0 |", "| High | 1 | 0 | 1 |"), {"11"}, True),
 ("Security report missing", drop(clean, "Security test report"), {"11"}, True),
 ("Rollback plan missing", drop(clean, "Override and rollback plan"), {"9"}, True),
 ("Data approval missing", drop(clean, "Data approval"), {"6"}, True),
 ("Risk level missing", sub(clean, "**Risk level:** HIGH", ""), {"2"}, True),
 ("Low risk, no fairness test", sub(sub(clean, "**Risk level:** HIGH", "**Risk level:** LOW"),
    "| AC6 | Largest difference was 1.8 percentage points | Pass |\n", ""), {"4"}, False),
 ("CT-002, weak evidence code cannot see", Path("CT-002 Release Pack.md").read_text(), set(), False),
 ("CT-003, clean release", Path("CT-003 Release Pack.md").read_text(), set(), False),
]
bad = 0
for name, text, fails, hold in cases:
    r = check(text)
    got = {k for k, x in r["results"].items() if x["status"] == "FAIL"}
    ok = got == fails and (r["recommendation"] == "HOLD") == hold
    bad += not ok
    print("OK  " if ok else "BAD ", name, "| failed rules:", sorted(got, key=int), "|", r["recommendation"])
print(f"{len(cases)-bad} of {len(cases)} cases correct")
