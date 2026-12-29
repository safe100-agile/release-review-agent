"""Release Review Agent: review screen.

Four screens: how it works, release list, release review and audit log.
The fact checker and Claude recommend. The named Go-Live Approver decides.

Run: python -m streamlit run app.py
"""
import time
from pathlib import Path

import anthropic
import streamlit as st

import auth
import guide
import reviewer
import store
from fact_checker import RULES, check, split_documents

FOLDER = Path(__file__).parent
DECISIONS = ["Go", "Go with conditions", "Hold"]


def require_login():
    """Stop here unless someone on the user list has signed in."""
    if "user" in st.session_state:
        return st.session_state["user"]
    st.title("Release Review Agent")
    try:
        users = dict(st.secrets["users"])
    except (KeyError, FileNotFoundError):
        st.error("No users are set up, so nobody can sign in. Run: python auth.py")
        st.stop()
    with st.form("login"):
        name = st.text_input("User name")
        password = st.text_input("Password", type="password")
        sent = st.form_submit_button("Sign in")
    if sent:
        name = name.strip().lower()
        if auth.check_password(users, name, password):
            st.session_state["user"] = name
            st.rerun()
        time.sleep(2)  # slows down password guessing
        st.error("Wrong user name or password.")
    st.stop()


def load_releases():
    """Every release pack in this folder. Only packs are read, never answer keys."""
    out = {}
    for path in sorted(FOLDER.glob("*Release Pack.md")):
        text = path.read_text(encoding="utf-8")
        result = check(text)
        store.save_release(result)
        verdicts = store.latest_review(result["release"], reviewer.fingerprint(text))
        if verdicts:
            result = reviewer.combine(result, verdicts)
        out[result["release"]] = (result, split_documents(text), text, bool(verdicts))
    return out


def agreement(recommendation, decision):
    """Did the human agree? Before Claude's review only a HOLD is final."""
    if recommendation not in ("HOLD", "GO WITH CONDITIONS", "GO"):
        return "No final recommendation yet"
    return "Agreed" if decision.upper() == recommendation else "Overrode the recommendation"


def release_list(releases):
    st.header("Releases")
    table = []
    for release, (r, _, _, reviewed) in releases.items():
        decision = store.latest_decision(release)
        table.append({"Release": release, "Feature": r["feature"], "Risk": r["risk"],
                      "Team status": r["team_status"], "Our recommendation": r["recommendation"],
                      "Claude review": "Done" if reviewed else "Not run",
                      "Decision": decision["decision"] if decision else "Waiting"})
    st.dataframe(table, hide_index=True, width="stretch")
    st.caption("Open 'Release review' on the left to see the findings and record a decision.")


def run_review(release, text):
    try:
        with st.spinner("Claude is reading the evidence..."):
            verdicts = reviewer.ask_claude(text)
    except (anthropic.AnthropicError, RuntimeError, TypeError, ValueError) as error:
        st.error(f"The review failed, so nothing was saved. {error}")
        return
    store.save_review(release, reviewer.fingerprint(text), reviewer.MODEL, verdicts)
    st.rerun()


def release_review(releases):
    release = st.selectbox("Release", list(releases))
    r, docs, text, reviewed = releases[release]
    check_id = store.record_check(r)

    st.header(f"{release}: {r['feature']}")
    a, b = st.columns(2)
    a.metric("Risk level", r["risk"])
    b.metric("Team status", r["team_status"])
    show = {"HOLD": st.error, "GO": st.success}.get(r["recommendation"], st.warning)
    show(f"Our recommendation: {r['recommendation']}")

    if not reviewed:
        st.write("Claude has not reviewed this evidence yet. Running the review sends the pack "
                 "to the Claude API and is billed.")
        if st.button("Run Claude review"):
            run_review(release, text)

    if r["hold_rules"]:
        st.subheader("Why hold")
        for k in r["hold_rules"]:
            x = r["results"][k]
            st.markdown(f"- **{RULES[k]['name']} (rule {k}):** {x['reason']} Source: {', '.join(x['sources'])}.")
    if r["conflicts"]:
        st.subheader("Checklist claims the evidence does not support")
        for c in r["conflicts"]:
            st.markdown(f"- {c}")

    st.subheader("All rules")
    st.dataframe([{"Rule": int(k), "Name": RULES[k]["name"], "Result": x["status"], "Reason": x["reason"],
                   "Source": ", ".join(x["sources"]) or "-"} for k, x in r["results"].items()],
                 hide_index=True, width="stretch")

    st.subheader("Evidence")
    for title, (label, body) in docs.items():
        name = label if title == "cover" else f"{label}: {title.capitalize()}"
        with st.expander(name):
            st.markdown(body)

    st.subheader("Decision")
    previous = store.latest_decision(release)
    if previous:
        st.info(f"Latest decision: {previous['decision']} by {previous['decided_by']} on {previous['time']}. "
                f"Reason: {previous['reason']}")
    st.write(f"You are acting as **{r['approver']}**. A new decision is added to the log; "
             "earlier ones are kept.")
    with st.form(f"decision-{release}", clear_on_submit=False):
        decision = st.radio("Your decision", DECISIONS, index=None)
        reason = st.text_area("Reason (required). For 'Go with conditions', list the conditions.")
        sent = st.form_submit_button("Record decision")
    if sent:
        if not decision:
            st.error("Choose a decision.")
        elif not reason.strip():
            st.error("A reason is required.")
        else:
            store.record_decision(release, check_id, f"{r['approver']} (login: {st.session_state['user']})", decision, reason.strip(),
                                  agreement(r["recommendation"], decision))
            st.success(f"Recorded: {decision}. See the audit log.")


def audit_log():
    st.header("Audit log")
    log = store.audit_trail()
    if not log:
        st.write("Nothing recorded yet.")
        return
    st.dataframe([{"Time": e["time"], "Release": e["release_id"], "Type": e["type"], "By": e["by_whom"],
                   "Recommendation": e["recommendation"], "Decision": e["decision"],
                   "Human vs recommendation": e["agreement"], "Reason": e["reason"]}
                  for e in log], hide_index=True, width="stretch")


st.set_page_config(page_title="Release Review Agent", layout="wide")
user = require_login()
st.sidebar.title("Release Review Agent")
st.sidebar.caption("Meridian Shield Insurance (fictional). Prototype on synthetic data.")
screen = st.sidebar.radio("Screen", ["How it works", "Release list", "Release review", "Audit log"])
st.sidebar.write(f"Signed in as **{user}**")
if st.sidebar.button("Sign out"):
    st.session_state.clear()
    st.rerun()
releases = load_releases()

if screen == "How it works":
    guide.how_it_works()
elif screen == "Release list":
    release_list(releases)
elif screen == "Release review":
    release_review(releases)
else:
    audit_log()
