# Fact check: CT-001

**Feature:** AI Claims Triage (motor claims)  
**Risk level:** HIGH  
**Team status:** GREEN  
**Recommendation: HOLD**

## Why hold

- **Fairness tested (rule 7):** Fairness criterion AC6 has no passed test. Source: Document 3, Document 5.
- **No change since approval (rule 8):** Release contains version 1.3, but the approval covers 1.2. Tests were run on version 1.2. Source: Cover page, Document 5, Document 6, Document 7.

## Checklist claims the evidence does not support

- "Fairness tested: Yes" (points to Document 5), but rule 7 failed.
- "Model approved: Yes" (points to Document 6), but rule 8 failed.

## All rules

| # | Rule | Result | Reason | Source |
|---|---|---|---|---|
| 1 | Named business owner | PASS | Owner: Farah Siddiqui, Motor Claims Manager | Document 1 |
| 2 | Risk rated | PASS | Risk level: HIGH | Document 2 |
| 3 | Evidence supports the risk rating | PENDING | Needs judgement. Claude will review this in part 2. | - |
| 4 | Every requirement has a passed test | FAIL | No test result for AC6. | Document 3, Document 5 |
| 5 | Tests really cover the requirements | PENDING | Needs judgement. Claude will review this in part 2. | - |
| 6 | Customer data use approved | PASS | Approved by Lucia Ferrari, Data Protection Lead on 12 February 2027. | Document 4 |
| 7 | Fairness tested | FAIL | Fairness criterion AC6 has no passed test. | Document 3, Document 5 |
| 8 | No change since approval | FAIL | Release contains version 1.3, but the approval covers 1.2. Tests were run on version 1.2. | Cover page, Document 5, Document 6, Document 7 |
| 9 | Human override and rollback | PASS | Override, rollback and rehearsal are recorded. | Document 8 |
| 10 | Monitoring and incident owner | PASS | Incident owner: Farah Siddiqui, Motor Claims Manager | Document 9 |
| 11 | Security tested, no serious finding open | PASS | No critical or high finding is open. | Document 11 |

**This is a recommendation. Anita Deshmukh, Head of Claims Products makes the decision.**
