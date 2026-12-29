# Release Review Agent: architecture note

A prototype on synthetic data. Meridian Shield Insurance is fictional.

## The problem

Before an AI feature goes live, someone has to decide whether it is safe and ready. The evidence sits in many documents from many teams, and a "GREEN" status or a "Pass" mark can hide a gap.

## What the application does

It reviews a release pack, reports gaps with their source documents and recommends **GO**, **GO WITH CONDITIONS** or **HOLD**. A named Go-Live Approver decides.

```text
Release pack (11 evidence summaries)
        |
        v
Fact checks (Python) ----> Evidence review (Claude)
        |                          |
        +-----------+--------------+
                    v
     Recommendation and hold rules (Python)
                    |
                    v
     Review screen: a person decides ----> Audit log (SQLite)
```

## Design decisions

| Decision | Reason |
|---|---|
| Code checks facts; Claude judges quality | Matching a version number needs no judgement. Deciding whether a test really covers a requirement does |
| Claude cannot clear a failure found by code | Hold rules must behave the same way every time |
| An unclear answer on a hold rule means HOLD | Missing evidence is never assumed to be good |
| A person decides, and must give a reason | Accountability stays with a named role |
| Audit records are only added | The database refuses changes and deletions |
| A review is tied to the exact pack | If the pack changes, the old review no longer applies |
| All database code is in one file | A move to PostgreSQL is contained |

## Parts

| File | Role |
|---|---|
| `rules.json` | The 11 rules and which of them can force a hold |
| `fact_checker.py` | Factual checks |
| `reviewer.py` | Claude review with a fixed answer format: pass, fail or unclear, with reason and sources |
| `store.py` | Releases, findings, reviews and decisions |
| `app.py`, `guide.py`, `auth.py` | Screens, the "How it works" page and login |

Built with Python, Streamlit, SQLite and Claude Opus 5.6.

## Prototype results on synthetic data

| Release | Planted problem | Fact checks alone | With Claude review |
|---|---|---|---|
| CT-001 | No fairness test; model changed after approval | HOLD | HOLD |
| CT-002 | Fairness tested for one customer group only | No factual gap | HOLD |
| CT-003 | None | No factual gap | GO |

**CT-002 is the point of the design:** every document was present and every test marked "Pass". The gap was found only by reading what had been tested.

**What these results do not show:**

- Three releases are too few to state an accuracy or false alarm rate.
- All three are the same high-risk feature.
- The releases were written with AI assistance, and a related AI reviews them. Independently written cases would be a fairer test.
- Each review was judged on one run. Answers can vary between runs.

## Required for production

| Area | Need |
|---|---|
| Evidence | Connectors to source systems, with each summary traceable to its original document |
| Identity | Company sign-on and roles, so only the approver can decide |
| Data | A managed database, backups, encryption and retention rules |
| Privacy | Control of what is sent to the model, and removal of personal data |
| Assurance | A larger test set, including unseen cases, rerun whenever rules, prompts or the model change |
| Security | A secrets manager and security testing of the application itself |
| Missing check | For medium and high risk: can a customer or claim be handed to a person? |
