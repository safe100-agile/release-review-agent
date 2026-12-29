# Release Review Agent: project brief

Read this first. It carries over the decisions made so far.

## About the owner
Enterprise Agile and AI PDLC coach. This is a personal portfolio project, not employer work. Explain things step by step in plain language. The owner must be able to explain every part in an interview.

## Purpose
Help an insurer check whether a new or changed AI feature is safe and ready to go live, given its risk level. The system reviews evidence, flags gaps with sources and recommends go, go with conditions or hold. A named human always decides.

## Fixed decisions
- Fictional mid-sized insurer: Meridian Shield Insurance. Objective: cut motor claim settlement from 12 days to 5.
- Synthetic data only. Use nothing from any employer, client or real organisation.
- Version 1 covers AI in the product. AI used to build the product is version 2.
- Three features: claim note summaries (LOW), customer policy chatbot (MEDIUM), claims triage (HIGH).
- Triage AI only suggests a route: fast-track, standard or investigate. A claims handler confirms it.
- Decision role is the "Go-Live Approver" (Anita Deshmukh, Head of Claims Products).
- Code checks facts and applies hold rules. Claude judges evidence quality. Claude cannot override a hold rule or approve a release.
- If evidence is missing or unclear, say so. Never guess.
- Every override by a human needs a recorded reason.
- Report results as "prototype results on synthetic data", never as business savings.

## Rules
Eleven rules, defined in `rules.json`. Rules 3 and 5 need Claude's judgement, and so does the quality of the evidence for 7, 9, 10 and 11.
Not built yet: a check, for MEDIUM and HIGH risk, that customers or claims can be handed to a person.

## Files
- `CT-001 Release Pack.md`: first synthetic release (11 documents, two planted gaps)
- `CT-001 Answer Key.md`: expected answer. The agent must never read this file during a review.
- `CT-002 Release Pack.md`: second synthetic release (all present and passed, but fairness tested for age band only)
- `CT-002 Answer Key.md`: expected answer. The agent must never read this file during a review.
- `CT-003 Release Pack.md`: third synthetic release, clean (expected GO). Its answer key is `CT-003 Answer Key.md`; the agent must never read it.
- `fact_checker.py`: part 1, facts only. Run: `python3 fact_checker.py "CT-001 Release Pack.md"`
- `test_fact_checker.py`: 14 cases. Run it after every change.
- `app.py`: review screen (Streamlit). Run: `python -m streamlit run app.py`
- `reviewer.py`: part 2, Claude judges evidence quality (rules 3, 5, 7, 9, 10, 11). Each run is billed.
- `test_reviewer.py`: 5 cases, no API call. Run it after changing `reviewer.py`.
- `auth.py`: login for the screen. Add a user: `python auth.py`. Passwords are kept only as salted codes in `.streamlit/secrets.toml`.
- `guide.py`: the "How it works" screen for new users. Keep it in step with the rules and process.
- `store.py`: all database code (SQLite, `release_review.db`). Audit records can only be added.

## Status
Done: process, rules, CT-001, fact checker (13 of 13 test cases correct), review screen, CT-002, SQLite database.

## Next steps, in order
1. (Done) Review screen: release list, release review, audit log. Decisions are go, go with conditions or hold, and a reason is always required.
2. (Done) SQLite database for releases, findings, decisions and reasons. Keep database code in its own file so it can move to PostgreSQL later.
3. (Done) CT-002: every document present and every test marked Pass, but the evidence is weak (for example, a fairness report covering one customer group). The fact checker should miss it and Claude should catch it.
4. (Done; CT-001 and CT-002 matched their answer keys on 2026-12-29) Claude evidence reviewer. Keep the API key in `.env` (ignored by git) or an environment variable. Never put it in code or chat.
5. Expand to 5 releases, then 40: 28 with gaps, 12 clean. Use 25 to tune and keep 15 unseen for the final test.
6. Architecture document, case study, 5-minute video.

## Targets on the 15 unseen releases
Gaps found 85% or more; false alarms under 15%; every finding linked to a source.
