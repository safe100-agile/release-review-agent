"""The 'How it works' screen: explains the process to someone new."""
import streamlit as st

from fact_checker import RULES

STORY = """
An AI release is supported by **11 documents**, each owned by a different team and usually held in a different system. The evidence from each one is brought together as a **structured summary**, and the summaries form a **release pack**. This application checks that pack, points out gaps and names the document behind each finding.
"""

FLOW = """digraph {
    rankdir=LR
    node [shape=box, style=rounded, fontname="sans-serif", fontsize=11]
    "Source\\nsystems" -> "11 structured\\nsummaries" -> "Application\\nchecks facts" -> "Claude judges\\nevidence"
    "Claude judges\\nevidence" -> "Recommendation" -> "Approver\\ndecides" -> "Audit log"
}"""

ROLES = """
| Who | Does what |
|---|---|
| This application | Checks facts, such as whether the tested version matches the released one, and applies the hold rules |
| Claude | Judges whether the evidence is good enough. It can't clear a failure found by the application |
| Go-Live Approver | Decides, and always gives a reason |
"""

OUTCOMES = """
| Recommendation | Meaning |
|---|---|
| **HOLD** | A serious gap. It shouldn't go live yet |
| **GO WITH CONDITIONS** | Gaps to fix or track, but none that forces a hold |
| **GO** | No gaps found. A person still decides |

Before Claude has reviewed a release, you may also see **judgement checks pending**: the application has finished its factual checks, but the evidence has not yet been judged.
"""

FIRST_REVIEW = """
1. Open **Release list** on the left. The team says GREEN.
2. Open **Release review** and choose **CT-002**.
3. Under **Evidence**, compare AC6 in Document 3 with the result in Document 5. What's missing?
4. If Claude hasn't reviewed it, click **Run Claude review** (each run is billed). Compare the answer with yours.
5. Under **Decision**, record your decision with a reason.
6. Find it in the **Audit log**.
"""

DOCUMENTS = """
| # | Document | What it shows | Owner | Potential source system |
|---|---|---|---|---|
| 1 | Business case | Why the feature exists and who is accountable | Business owner | Document library, such as SharePoint |
| 2 | Risk assessment | The risk level and the evidence required | Risk team | AI inventory or risk management tool |
| 3 | Requirements and acceptance criteria | What the feature must do | Product owner | Jira or Azure DevOps |
| 4 | Data approval | The data may be used for this purpose | Data protection lead | Privacy management tool |
| 5 | Test report | What was tested, on which version | Test lead | Test management tool or delivery pipeline |
| 6 | Model approval record | Which model version is approved | Model risk group | Model registry, such as MLflow |
| 7 | Change log | What changed and when | Data science and engineering | Git, model registry or change tickets |
| 8 | Override and rollback plan | People can overrule the AI or switch it off | Technology lead | Runbook or wiki, such as Confluence |
| 9 | Monitoring and incident plan | How problems are spotted and handled | Operations and business owner | Monitoring tools and runbooks |
| 10 | Team readiness checklist | What the team says is complete | Release manager | Release management tool, such as ServiceNow |
| 11 | Security test report | Security was tested and serious findings closed | Security tester | Security testing or vulnerability tool |
"""

LIMITS = """
- A prototype. All companies, people and figures are fictional.
- Results so far come from three example releases, so they don't show how reliable it is.
- It is not yet connected to any source system. The summaries are prepared by hand as example data.
- The checks are only as good as the summaries. A live version must keep each one traceable to its original document.
- The login is simple, and everyone who signs in can record decisions.
- Online, the history may be reset.
"""


def how_it_works():
    st.header("How it works")
    st.write("This tool checks whether an AI feature is safe and ready to go live at Meridian Shield "
             "Insurance, a fictional insurer. It recommends. A named person decides.")

    st.subheader("Where the evidence comes from")
    st.markdown(STORY)
    st.markdown(DOCUMENTS)
    st.info("The source systems show how this could work in a real organisation. This prototype is not "
            "connected to them: it reads example summaries prepared for a fictional insurer.")

    st.subheader("The process")
    st.graphviz_chart(FLOW, width="stretch")

    st.subheader("Who does what")
    st.markdown(ROLES)
    st.subheader("What the recommendation means")
    st.markdown(OUTCOMES)
    st.subheader("Try it: your first review")
    st.markdown(FIRST_REVIEW)

    with st.expander("The 11 rules"):
        rows = [{"Rule": int(k), "Name": x["name"], "Judged by": "Claude" if x.get("judgement") else "This application",
                 "Can force a hold for": ", ".join(x["hold_for"]) or "Never"} for k, x in RULES.items()]
        st.dataframe(rows, hide_index=True, width="stretch")
        st.caption("Claude also judges the quality of the evidence for rules 7, 9, 10 and 11. "
                   "If it finds that evidence unclear, a rule that can force a hold does so.")
    with st.expander("Limits of this prototype"):
        st.markdown(LIMITS)
