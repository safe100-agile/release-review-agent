# Is this AI feature ready to go live?

**A release review agent for insurance. Personal portfolio prototype on synthetic data.**

## The situation

Meridian Shield Insurance, a fictional insurer, wants to cut motor claim settlement from 12 days to 5. One step is AI that suggests a route for each new claim: fast-track, standard or investigate. A claims handler confirms it.

The risk is real even in a fictional company: a genuine customer could be sent for investigation, or one group could be investigated more than another.

## The problem

Release evidence sits in many documents owned by many teams. A team can report GREEN, with every box ticked, while the evidence underneath does not support it.

## The solution

The application reviews 11 evidence summaries and recommends **GO**, **GO WITH CONDITIONS** or **HOLD**, naming the source of each gap.

- **The application checks facts:** for example, is the released model version the approved one?
- **Claude judges quality:** do the tests really cover what was required?
- **A named person decides,** and must give a reason. The decision is logged.

Claude cannot clear a failure found by the application, and cannot approve a release.

## What happened on three releases

| Release | Team said | Factual checks alone | With Claude |
|---|---|---|---|
| CT-001: no fairness test, model changed after approval | GREEN | HOLD | HOLD |
| CT-002: fairness tested for age only | GREEN | No factual gap | **HOLD** |
| CT-003: nothing wrong | GREEN | No factual gap | **GO** |

CT-002 shows the value. Every document was present and every test marked "Pass". Claude read what was actually tested and found that region and preferred language were missing.

## My role

I set the problem, the decision process and the guardrails: who decides, what forces a hold, and what AI may not do. I built the prototype with AI coding assistance.

## What I learned

1. **A tick is a claim, not proof.** Readiness checks need to read the evidence.
2. **Split the work.** Use code for what must be consistent, AI for what needs judgement and people for accountability.
3. **Define the clean case too.** A reviewer that only ever says HOLD is no use.

## Limits and next steps

These are prototype results on three synthetic releases, written with AI assistance and reviewed by a related AI. They do not establish an accuracy rate. Next: independently written test cases, other risk levels, links to source systems, company sign-on and a managed database.
