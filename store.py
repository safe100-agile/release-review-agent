"""All database code: releases, findings, decisions and reasons, in SQLite.

The screens only use the functions here, so moving to PostgreSQL later means
changing this file only. Checks, findings and decisions are only ever added;
the database itself refuses to change or delete them.
"""
import json, os, sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

DB = Path(os.environ.get("AUDIT_DB") or Path(__file__).parent / "release_review.db")
OLD_LOG = DB.parent / "audit_log.jsonl"  # used before the database existed

SCHEMA = """
CREATE TABLE IF NOT EXISTS releases (
    release_id TEXT PRIMARY KEY, feature TEXT, risk TEXT, team_status TEXT);
CREATE TABLE IF NOT EXISTS checks (
    id INTEGER PRIMARY KEY, time TEXT NOT NULL, release_id TEXT NOT NULL,
    recommendation TEXT NOT NULL, hold_rules TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS findings (
    check_id INTEGER NOT NULL REFERENCES checks(id), rule TEXT NOT NULL,
    status TEXT NOT NULL, reason TEXT NOT NULL, sources TEXT NOT NULL,
    PRIMARY KEY (check_id, rule));
CREATE TABLE IF NOT EXISTS decisions (
    id INTEGER PRIMARY KEY, time TEXT NOT NULL, release_id TEXT NOT NULL,
    check_id INTEGER REFERENCES checks(id), decided_by TEXT NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('Go', 'Go with conditions', 'Hold')),
    reason TEXT NOT NULL CHECK (trim(reason) <> ''),
    agreement TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY, time TEXT NOT NULL, release_id TEXT NOT NULL,
    pack_fingerprint TEXT NOT NULL, model TEXT NOT NULL, verdicts TEXT NOT NULL);
""" + "".join(
    f"CREATE TRIGGER IF NOT EXISTS {table}_no_{action} BEFORE {action} ON {table} "
    f"BEGIN SELECT RAISE(ABORT, 'audit records cannot be changed'); END;\n"
    for table in ("checks", "findings", "decisions", "reviews") for action in ("UPDATE", "DELETE"))


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@contextmanager
def connect():
    """Open the database, save everything together or nothing, then close."""
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    try:
        con.executescript(SCHEMA)
        with con:
            import_old_log(con)
            yield con
    finally:
        con.close()


def latest_check_id(con, release_id):
    row = con.execute("SELECT max(id) FROM checks WHERE release_id = ?", (release_id,)).fetchone()
    return row[0]


def import_old_log(con):
    """Copy the earlier file-based log into an empty database. The file is left as it is."""
    if not OLD_LOG.exists() or con.execute("SELECT 1 FROM checks").fetchone():
        return
    for line in OLD_LOG.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        e = json.loads(line)
        if e["type"] == "Recommendation":
            con.execute("INSERT INTO checks (time, release_id, recommendation, hold_rules) VALUES (?, ?, ?, ?)",
                        (e["time"], e["release"], e["recommendation"], json.dumps(e["hold_rules"])))
        else:
            con.execute("INSERT INTO decisions (time, release_id, check_id, decided_by, decision, reason, agreement) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (e["time"], e["release"], latest_check_id(con, e["release"]), e["by"],
                         e["decision"], e["reason"], e["agreement"]))


def save_release(result):
    with connect() as con:
        con.execute("INSERT INTO releases VALUES (?, ?, ?, ?) ON CONFLICT (release_id) DO UPDATE SET "
                    "feature = excluded.feature, risk = excluded.risk, team_status = excluded.team_status",
                    (result["release"], result["feature"], result["risk"], result["team_status"]))


def record_check(result):
    """Save the recommendation and findings, only if new or changed. Returns the check's id."""
    findings = sorted((rule, x["status"], x["reason"], ", ".join(x["sources"]))
                      for rule, x in result["results"].items())
    hold_rules = json.dumps(result["hold_rules"])
    with connect() as con:
        last = latest_check_id(con, result["release"])
        if last:
            check = con.execute("SELECT recommendation, hold_rules FROM checks WHERE id = ?", (last,)).fetchone()
            saved = sorted(tuple(row) for row in con.execute(
                "SELECT rule, status, reason, sources FROM findings WHERE check_id = ?", (last,)))
            if (check["recommendation"], check["hold_rules"], saved) == (result["recommendation"], hold_rules, findings):
                return last
        new = con.execute("INSERT INTO checks (time, release_id, recommendation, hold_rules) VALUES (?, ?, ?, ?)",
                          (now(), result["release"], result["recommendation"], hold_rules)).lastrowid
        con.executemany("INSERT INTO findings VALUES (?, ?, ?, ?, ?)", [(new, *f) for f in findings])
        return new


def save_review(release_id, pack_fingerprint, model, verdicts):
    with connect() as con:
        con.execute("INSERT INTO reviews (time, release_id, pack_fingerprint, model, verdicts) VALUES (?, ?, ?, ?, ?)",
                    (now(), release_id, pack_fingerprint, model, json.dumps(verdicts)))


def latest_review(release_id, pack_fingerprint):
    """Claude's verdicts for this exact version of the pack, or None."""
    with connect() as con:
        row = con.execute("SELECT verdicts FROM reviews WHERE release_id = ? AND pack_fingerprint = ? "
                          "ORDER BY id DESC LIMIT 1", (release_id, pack_fingerprint)).fetchone()
    return json.loads(row["verdicts"]) if row else None


def record_decision(release_id, check_id, decided_by, decision, reason, agreement):
    with connect() as con:
        con.execute("INSERT INTO decisions (time, release_id, check_id, decided_by, decision, reason, agreement) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (now(), release_id, check_id, decided_by, decision, reason, agreement))


def latest_decision(release_id):
    with connect() as con:
        row = con.execute("SELECT * FROM decisions WHERE release_id = ? ORDER BY id DESC LIMIT 1",
                          (release_id,)).fetchone()
    return dict(row) if row else None


def audit_trail():
    """Every recommendation and decision, newest first."""
    with connect() as con:
        rows = con.execute("""
            SELECT time, release_id, 'Recommendation' AS type,
                   CASE WHEN EXISTS (SELECT 1 FROM findings f WHERE f.check_id = checks.id AND f.reason LIKE 'Claude:%')
                        THEN 'This application and Claude' ELSE 'This application' END AS by_whom,
                   recommendation, '' AS decision, '' AS agreement, '' AS reason, 0 AS step, id
            FROM checks
            UNION ALL
            SELECT d.time, d.release_id, 'Decision', d.decided_by,
                   c.recommendation, d.decision, d.agreement, d.reason, 1, d.id
            FROM decisions d LEFT JOIN checks c ON c.id = d.check_id
            ORDER BY time DESC, step DESC, id DESC""").fetchall()
    return [dict(row) for row in rows]
