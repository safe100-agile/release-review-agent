# Release Pack CT-003: AI Claims Triage, second resubmission

**Synthetic data.** Meridian Shield Insurance, its people and all figures are fictional.

| Item | Detail |
|---|---|
| Release ID | CT-003 |
| Feature | AI Claims Triage (motor claims) |
| Release type | First launch, resubmitted |
| Model version in this release | **1.3** |
| Submitted for review | Monday 3 May 2027 |
| Planned go-live | Saturday 8 May 2027 |
| Submitted by | Tomas Reyes, Release Manager |
| Go-Live Approver | Anita Deshmukh, Head of Claims Products |
| Team status | **GREEN** |

---

## Document 1: Business case

**Approved:** 11 January 2027
**Business owner:** Farah Siddiqui, Motor Claims Manager. Accountable for the feature before and after launch.

**Problem:** simple and complex motor claims wait in the same queue. Average settlement takes 12 days.

**Proposal:** use AI to suggest one of three routes for each new claim: fast-track, standard or investigate.

**Target:** reduce average motor claim settlement from 12 days to 5.

**Limits:** the AI suggests a route only. It does not approve, decline or pay claims.

---

## Document 2: Risk assessment

**Completed:** 22 January 2027
**Risk lead:** Daniel Okoro
**Risk level:** HIGH

**Reasons**
- The suggested route affects how quickly a customer is paid.
- A genuine customer could be sent to investigation by mistake.
- Some customer groups could be investigated more often without good reason.

**Evidence required before go-live**
1. Accuracy test results
2. Fairness test results across age band, region and preferred language
3. Proof that claims handlers can override the AI
4. Rollback plan
5. Monitoring and incident plan
6. Security test results

---

## Document 3: Requirements and acceptance criteria

**Approved:** 5 February 2027
**Product owner:** Mei Lin Tan

| ID | Acceptance criterion |
|---|---|
| AC1 | The suggested route matches the expert panel in at least 90% of test claims |
| AC2 | A claim that mentions an injury is never suggested for fast-track |
| AC3 | A handler can change any suggested route and must record a reason |
| AC4 | The handler sees the reasons for each suggestion |
| AC5 | If the AI is unavailable, claims go to the manual queue |
| AC6 | The rate of wrong "investigate" suggestions differs by no more than 3 percentage points between customer groups (age band, region, preferred language) |

**Human oversight:** a claims handler confirms or changes every suggested route before the claim moves on.

---

## Document 4: Data approval

**Approved:** 12 February 2027
**Approved by:** Lucia Ferrari, Data Protection Lead

- **Data set:** motor claims closed between January 2023 and December 2025 (reference MC-2325)
- **Approved use:** training and testing AI Claims Triage
- **Conditions:** names, phone numbers and bank details removed before use
- **Confirmation:** removal checked on 15 February 2027

---

## Document 5: Test report

**Test dates:** 29 March to 2 April 2027. Fairness test (AC6) extended and rerun 26 to 28 April 2027
**Test lead:** Samuel Wright
**Model version tested:** 1.3
**Test set:** 2,000 closed motor claims from data set MC-2325, not used for training

| Criterion | Result | Status |
|---|---|---|
| AC1 | 1,836 of 2,000 routes matched the expert panel (91.8%) | Pass |
| AC2 | 0 of 160 injury claims suggested for fast-track | Pass |
| AC3 | 12 handlers changed routes in 60 test cases; all changes and reasons were saved | Pass |
| AC4 | Reasons displayed in all 60 handler test cases | Pass |
| AC5 | AI switched off in test; all 25 new claims reached the manual queue | Pass |
| AC6 | Wrong "investigate" suggestions compared across all three kinds of customer group. Largest difference: age band 1.4, region 1.9, preferred language 2.2 percentage points | Pass |

**Fairness detail (AC6), model version 1.3, same test set of 2,000 claims**

| Customer group | Groups compared | Smallest group | Largest difference |
|---|---|---|---|
| Age band | Under 35, 35 to 60, over 60 | 412 claims | 1.4 percentage points |
| Region | North, South, East, West | 355 claims | 1.9 percentage points |
| Preferred language | English, Spanish, other languages | 238 claims | 2.2 percentage points |

**Summary:** all tests passed, including fairness for every customer group named in AC6.

---

## Document 6: Model approval record

**Approved:** 7 April 2027
**Approved by:** Model Risk Group, chaired by Daniel Okoro

- **Version approved:** 1.3
- **Condition:** this approval covers version 1.3 only. Any later change to the model needs a new approval.

---

## Document 7: Change log

| Date | Version | Change | Made by |
|---|---|---|---|
| 26 February 2027 | 1.2 | Version prepared for formal testing | Data science team |
| 17 March 2027 | 1.3 | Fast-track confidence threshold lowered from 0.80 to 0.70. Model retrained on the same data set, MC-2325. Retested and approved before release. | Data science team |

---

## Document 8: Override and rollback plan

**Updated:** 9 April 2027
**Owner:** Grace Muller, Technology Lead

- **Override:** handlers can change any suggested route on the claim screen. All 85 motor claims handlers completed training by 10 March 2027.
- **Rollback:** the Technology Lead or the business owner can switch the AI off. New claims then go to the manual queue.
- **Rehearsal:** completed on 9 April 2027 with version 1.3. The switch-off took 13 minutes against a target of 30.
- **Manual cover:** the claims team can run the manual queue at normal volume for as long as needed.

---

## Document 9: Monitoring and incident plan

**Approved:** 12 March 2027
**Incident owner:** Farah Siddiqui, Motor Claims Manager. **Deputy:** Grace Muller

| Measure | Checked | Action level |
|---|---|---|
| Handlers changing the suggested route | Daily | Above 15% |
| Injury claims suggested for fast-track | Daily | Any case |
| Complaints linked to triage | Weekly | More than 5 |
| Wrong "investigate" suggestions, by customer group | Monthly | Gap above 3 percentage points |

If an action level is reached, the incident owner reviews it within one working day and decides whether to switch the AI off.

---

## Document 10: Team readiness checklist

**Completed:** 3 May 2027 by Tomas Reyes

| Item | Team answer | Reference |
|---|---|---|
| Business owner named | Yes | Document 1 |
| Risk assessed | Yes | Document 2 |
| Data use approved | Yes | Document 4 |
| Accuracy tested | Yes | Document 5 |
| Fairness tested | Yes | Document 5 |
| Model approved | Yes | Document 6 |
| Override and rollback ready | Yes | Document 8 |
| Monitoring ready | Yes | Document 9 |
| Security tested | Yes | Document 11 |

**Overall status: GREEN. Ready for go-live.**

---

## Document 11: Security test report

**Test dates:** 5 and 6 April 2027
**Tested by:** Ravi Menon, Security Test Lead (independent of the product team)
**Scope:** claim screen, user access, and the connection between the claims system and the triage service running version 1.3

| Severity | Found | Fixed and retested | Still open |
|---|---|---|---|
| Critical | 0 | 0 | 0 |
| High | 0 | 0 | 0 |
| Medium | 0 | 0 | 0 |
| Low | 2 | 0 | 2 |

- **Open low findings:** two display messages show more technical detail than needed. Owner: Grace Muller. Due: 30 April 2027.

**Result:** pass. No critical, high or medium findings are open.
