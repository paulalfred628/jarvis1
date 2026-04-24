"""
JARVIS Research Operations Agent — Project state machine, event log, deadline tracker.

Tracks research projects through clearly defined states, monitors time-sensitive deadlines
(e.g., two-week funding windows), logs all events chronologically, and triggers downstream
actions automatically on key state transitions.

This is the "brainstem" of any research project JARVIS is managing.

State machine overview:
  INITIATED → SAMPLE_REQUEST_SENT → AWAITING_PI_REPLY → PI_ACCEPTED → CONNECTING_BRADY
           → BRADY_CONNECTED → FUNDING_WINDOW_OPEN → FUNDED → SAMPLE_APPROVED
           → SAMPLE_RECEIVED → COMPLETED

Any state can transition to BLOCKED, and BLOCKED can unblock to any state.
"""

import json
import logging
import sqlite3
import time
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Optional

log = logging.getLogger("jarvis.research_ops")

DB_PATH = Path(__file__).parent / "data" / "jarvis.db"


def _get_db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class ProjectState(str, Enum):
    """All possible states in the research project state machine."""
    INITIATED             = "INITIATED"
    SAMPLE_REQUEST_SENT   = "SAMPLE_REQUEST_SENT"
    AWAITING_PI_REPLY     = "AWAITING_PI_REPLY"
    PI_ACCEPTED           = "PI_ACCEPTED"
    PI_DECLINED           = "PI_DECLINED"
    CONNECTING_BRADY      = "CONNECTING_BRADY"
    BRADY_CONNECTED       = "BRADY_CONNECTED"
    FUNDING_WINDOW_OPEN   = "FUNDING_WINDOW_OPEN"
    FUNDING_WINDOW_CLOSING = "FUNDING_WINDOW_CLOSING"   # < warning_days remaining
    FUNDING_WINDOW_EXPIRED = "FUNDING_WINDOW_EXPIRED"
    FUNDED                = "FUNDED"
    SAMPLE_APPROVED       = "SAMPLE_APPROVED"
    SAMPLE_RECEIVED       = "SAMPLE_RECEIVED"
    BLOCKED               = "BLOCKED"
    COMPLETED             = "COMPLETED"


class ActorStatus(str, Enum):
    """Reply / engagement status for a project actor."""
    PENDING   = "PENDING"    # Not yet contacted
    CONTACTED = "CONTACTED"  # Reached out, awaiting reply
    REPLIED   = "REPLIED"    # Has replied (neutral)
    ACCEPTED  = "ACCEPTED"   # Accepted / agreed
    DECLINED  = "DECLINED"   # Declined / refused
    CONNECTED = "CONNECTED"  # Successfully connected to the project


class EventType(str, Enum):
    """Types of events that can appear in the chronological log."""
    STATE_CHANGE     = "STATE_CHANGE"
    ACTOR_UPDATE     = "ACTOR_UPDATE"
    DEADLINE_SET     = "DEADLINE_SET"
    DEADLINE_WARNING = "DEADLINE_WARNING"
    DEADLINE_EXPIRED = "DEADLINE_EXPIRED"
    ACTION_TRIGGERED = "ACTION_TRIGGERED"
    NOTE             = "NOTE"
    EMAIL_SENT       = "EMAIL_SENT"
    EMAIL_RECEIVED   = "EMAIL_RECEIVED"
    MEETING          = "MEETING"
    BLOCKED          = "BLOCKED"
    UNBLOCKED        = "UNBLOCKED"


# ---------------------------------------------------------------------------
# Valid transitions
# ---------------------------------------------------------------------------

VALID_TRANSITIONS: dict[str, list[str]] = {
    ProjectState.INITIATED: [
        ProjectState.SAMPLE_REQUEST_SENT,
        ProjectState.AWAITING_PI_REPLY,
        ProjectState.BLOCKED,
    ],
    ProjectState.SAMPLE_REQUEST_SENT: [
        ProjectState.AWAITING_PI_REPLY,
        ProjectState.BLOCKED,
    ],
    ProjectState.AWAITING_PI_REPLY: [
        ProjectState.PI_ACCEPTED,
        ProjectState.PI_DECLINED,
        ProjectState.BLOCKED,
    ],
    ProjectState.PI_ACCEPTED: [
        ProjectState.CONNECTING_BRADY,
        ProjectState.FUNDING_WINDOW_OPEN,
        ProjectState.BLOCKED,
    ],
    ProjectState.PI_DECLINED: [
        ProjectState.INITIATED,
        ProjectState.SAMPLE_REQUEST_SENT,
        ProjectState.BLOCKED,
    ],
    ProjectState.CONNECTING_BRADY: [
        ProjectState.BRADY_CONNECTED,
        ProjectState.BLOCKED,
    ],
    ProjectState.BRADY_CONNECTED: [
        ProjectState.FUNDING_WINDOW_OPEN,
        ProjectState.FUNDED,
        ProjectState.BLOCKED,
    ],
    ProjectState.FUNDING_WINDOW_OPEN: [
        ProjectState.FUNDING_WINDOW_CLOSING,
        ProjectState.FUNDED,
        ProjectState.FUNDING_WINDOW_EXPIRED,
        ProjectState.BLOCKED,
    ],
    ProjectState.FUNDING_WINDOW_CLOSING: [
        ProjectState.FUNDED,
        ProjectState.FUNDING_WINDOW_EXPIRED,
        ProjectState.BLOCKED,
    ],
    ProjectState.FUNDING_WINDOW_EXPIRED: [
        ProjectState.INITIATED,
        ProjectState.BLOCKED,
    ],
    ProjectState.FUNDED: [
        ProjectState.SAMPLE_APPROVED,
        ProjectState.BLOCKED,
    ],
    ProjectState.SAMPLE_APPROVED: [
        ProjectState.SAMPLE_RECEIVED,
        ProjectState.BLOCKED,
    ],
    ProjectState.SAMPLE_RECEIVED: [
        ProjectState.COMPLETED,
        ProjectState.BLOCKED,
    ],
    # BLOCKED can go anywhere (manual override to unblock)
    ProjectState.BLOCKED: list(ProjectState),
    ProjectState.COMPLETED: [],
}

# States that automatically fire a named downstream trigger on entry
AUTO_TRIGGERS: dict[str, str] = {
    ProjectState.PI_ACCEPTED:              "connect_brady",
    ProjectState.BRADY_CONNECTED:          "open_funding_window",
    ProjectState.FUNDING_WINDOW_CLOSING:   "alert_deadline_closing",
    ProjectState.FUNDING_WINDOW_EXPIRED:   "alert_deadline_expired",
}

# Human-readable state labels for voice / logs
STATE_LABELS: dict[str, str] = {
    ProjectState.INITIATED:             "Initiated",
    ProjectState.SAMPLE_REQUEST_SENT:   "Sample request sent",
    ProjectState.AWAITING_PI_REPLY:     "Awaiting PI reply",
    ProjectState.PI_ACCEPTED:           "PI accepted",
    ProjectState.PI_DECLINED:           "PI declined",
    ProjectState.CONNECTING_BRADY:      "Connecting to Brady",
    ProjectState.BRADY_CONNECTED:       "Brady connected",
    ProjectState.FUNDING_WINDOW_OPEN:   "Funding window open",
    ProjectState.FUNDING_WINDOW_CLOSING: "Funding window closing",
    ProjectState.FUNDING_WINDOW_EXPIRED: "Funding window expired",
    ProjectState.FUNDED:                "Funded",
    ProjectState.SAMPLE_APPROVED:       "Sample approved",
    ProjectState.SAMPLE_RECEIVED:       "Sample received",
    ProjectState.BLOCKED:               "BLOCKED",
    ProjectState.COMPLETED:             "Completed",
}


# ---------------------------------------------------------------------------
# Database initialisation
# ---------------------------------------------------------------------------

def init_research_ops_db():
    conn = _get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS research_projects (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            description TEXT    DEFAULT '',
            state       TEXT    NOT NULL DEFAULT 'INITIATED',
            prev_state  TEXT    DEFAULT '',
            created_at  REAL    NOT NULL,
            updated_at  REAL    NOT NULL,
            completed_at REAL,
            metadata    TEXT    DEFAULT '{}'
        );
        CREATE INDEX IF NOT EXISTS idx_rp_state   ON research_projects(state);
        CREATE INDEX IF NOT EXISTS idx_rp_updated ON research_projects(updated_at DESC);

        CREATE TABLE IF NOT EXISTS research_actors (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id   INTEGER NOT NULL,
            name         TEXT    NOT NULL,
            role         TEXT    DEFAULT '',
            status       TEXT    NOT NULL DEFAULT 'PENDING',
            email        TEXT    DEFAULT '',
            notes        TEXT    DEFAULT '',
            contacted_at REAL,
            replied_at   REAL,
            updated_at   REAL    NOT NULL,
            FOREIGN KEY (project_id) REFERENCES research_projects(id)
        );
        CREATE INDEX IF NOT EXISTS idx_ra_project ON research_actors(project_id);

        CREATE TABLE IF NOT EXISTS research_events (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id  INTEGER NOT NULL,
            event_type  TEXT    NOT NULL,
            actor       TEXT    DEFAULT '',
            description TEXT    NOT NULL,
            old_state   TEXT    DEFAULT '',
            new_state   TEXT    DEFAULT '',
            created_at  REAL    NOT NULL,
            FOREIGN KEY (project_id) REFERENCES research_projects(id)
        );
        CREATE INDEX IF NOT EXISTS idx_re_project ON research_events(project_id, created_at);

        CREATE TABLE IF NOT EXISTS research_deadlines (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id   INTEGER NOT NULL,
            name         TEXT    NOT NULL,
            due_at       REAL    NOT NULL,
            warning_days INTEGER DEFAULT 3,
            status       TEXT    DEFAULT 'active',
            notes        TEXT    DEFAULT '',
            created_at   REAL    NOT NULL,
            updated_at   REAL    NOT NULL,
            FOREIGN KEY (project_id) REFERENCES research_projects(id)
        );
        CREATE INDEX IF NOT EXISTS idx_rd_project ON research_deadlines(project_id);
        CREATE INDEX IF NOT EXISTS idx_rd_due     ON research_deadlines(due_at, status);
    """)
    conn.commit()
    conn.close()
    log.info("Research ops DB initialised")


# ---------------------------------------------------------------------------
# Core manager
# ---------------------------------------------------------------------------

class ResearchOpsManager:
    """State machine manager for research projects.

    Thread-safe via SQLite WAL mode + per-call connections.
    """

    def __init__(self):
        init_research_ops_db()

    # ------------------------------------------------------------------
    # Projects
    # ------------------------------------------------------------------

    def create_project(
        self,
        name: str,
        description: str = "",
        initial_state: str = ProjectState.INITIATED,
        metadata: dict | None = None,
    ) -> int:
        """Create a new research project. Returns project id."""
        now = time.time()
        conn = _get_db()
        cur = conn.execute(
            "INSERT INTO research_projects "
            "(name, description, state, created_at, updated_at, metadata) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (name, description, initial_state, now, now, json.dumps(metadata or {})),
        )
        project_id = cur.lastrowid
        conn.commit()
        conn.close()

        self._log_event(
            project_id, EventType.STATE_CHANGE, "",
            f"Project '{name}' created in state {STATE_LABELS.get(initial_state, initial_state)}",
            "", initial_state,
        )
        log.info(f"Research project #{project_id} created: {name}")
        return project_id

    def get_project(self, project_id: int) -> dict | None:
        conn = _get_db()
        row = conn.execute(
            "SELECT * FROM research_projects WHERE id = ?", (project_id,)
        ).fetchone()
        conn.close()
        if not row:
            return None
        d = dict(row)
        d["metadata"] = json.loads(d.get("metadata") or "{}")
        d["actors"] = self.get_actors(project_id)
        d["deadlines"] = self._get_deadlines(project_id)
        return d

    def get_all_projects(self) -> list[dict]:
        conn = _get_db()
        rows = conn.execute(
            "SELECT * FROM research_projects ORDER BY updated_at DESC"
        ).fetchall()
        conn.close()
        projects = []
        for row in rows:
            d = dict(row)
            d["metadata"] = json.loads(d.get("metadata") or "{}")
            projects.append(d)
        return projects

    def get_active_projects(self) -> list[dict]:
        """Projects that are not completed or declined."""
        conn = _get_db()
        rows = conn.execute(
            "SELECT * FROM research_projects "
            "WHERE state NOT IN ('COMPLETED', 'PI_DECLINED', 'FUNDING_WINDOW_EXPIRED') "
            "ORDER BY updated_at DESC"
        ).fetchall()
        conn.close()
        projects = []
        for row in rows:
            d = dict(row)
            d["metadata"] = json.loads(d.get("metadata") or "{}")
            projects.append(d)
        return projects

    # ------------------------------------------------------------------
    # State transitions
    # ------------------------------------------------------------------

    def transition(
        self,
        project_id: int,
        new_state: str,
        actor: str = "",
        note: str = "",
        force: bool = False,
    ) -> tuple[bool, str | None]:
        """Transition a project to a new state.

        Returns (success, trigger_name | None).
        trigger_name is set when an automatic downstream action should fire.
        """
        project = self.get_project(project_id)
        if not project:
            log.warning(f"Transition failed: project {project_id} not found")
            return False, None

        old_state = project["state"]
        valid_next = VALID_TRANSITIONS.get(old_state, [])

        if new_state not in valid_next and not force:
            log.warning(
                f"Invalid transition {old_state} → {new_state} for project {project_id}. "
                f"Valid: {valid_next}"
            )
            return False, None

        now = time.time()
        conn = _get_db()
        conn.execute(
            "UPDATE research_projects SET state=?, prev_state=?, updated_at=?, completed_at=? "
            "WHERE id=?",
            (
                new_state, old_state, now,
                now if new_state == ProjectState.COMPLETED else None,
                project_id,
            ),
        )
        conn.commit()
        conn.close()

        desc = f"State changed: {STATE_LABELS.get(old_state, old_state)} → {STATE_LABELS.get(new_state, new_state)}"
        if note:
            desc += f". {note}"
        if actor:
            desc += f" (by {actor})"

        self._log_event(project_id, EventType.STATE_CHANGE, actor, desc, old_state, new_state)

        trigger = AUTO_TRIGGERS.get(new_state)
        if trigger:
            self._log_event(
                project_id, EventType.ACTION_TRIGGERED, "system",
                f"Auto-trigger fired: {trigger}",
                old_state, new_state,
            )
            log.info(f"Auto-trigger '{trigger}' fired for project {project_id}")

        log.info(f"Project {project_id}: {old_state} → {new_state}")
        return True, trigger

    # ------------------------------------------------------------------
    # Actors
    # ------------------------------------------------------------------

    def add_actor(
        self,
        project_id: int,
        name: str,
        role: str = "",
        email: str = "",
        notes: str = "",
    ) -> int:
        """Add an actor (PI, collaborator, funder, etc.) to a project."""
        now = time.time()
        conn = _get_db()
        cur = conn.execute(
            "INSERT INTO research_actors "
            "(project_id, name, role, status, email, notes, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (project_id, name, role, ActorStatus.PENDING, email, notes, now),
        )
        actor_id = cur.lastrowid
        conn.commit()
        conn.close()

        self._log_event(
            project_id, EventType.ACTOR_UPDATE, name,
            f"Actor added: {name} ({role})",
        )
        return actor_id

    def update_actor(
        self,
        actor_id: int,
        status: str | None = None,
        notes: str | None = None,
    ) -> bool:
        now = time.time()
        conn = _get_db()
        row = conn.execute(
            "SELECT * FROM research_actors WHERE id = ?", (actor_id,)
        ).fetchone()
        if not row:
            conn.close()
            return False

        actor = dict(row)
        new_status = status or actor["status"]
        new_notes = notes if notes is not None else actor["notes"]

        contacted_at = actor["contacted_at"]
        replied_at = actor["replied_at"]
        if status == ActorStatus.CONTACTED and not contacted_at:
            contacted_at = now
        if status in (ActorStatus.REPLIED, ActorStatus.ACCEPTED, ActorStatus.DECLINED) and not replied_at:
            replied_at = now

        conn.execute(
            "UPDATE research_actors SET status=?, notes=?, contacted_at=?, replied_at=?, updated_at=? "
            "WHERE id=?",
            (new_status, new_notes, contacted_at, replied_at, now, actor_id),
        )
        conn.commit()

        project_id = actor["project_id"]
        self._log_event(
            project_id, EventType.ACTOR_UPDATE, actor["name"],
            f"{actor['name']} status → {new_status}" + (f": {notes}" if notes else ""),
        )
        conn.close()
        return True

    def get_actors(self, project_id: int) -> list[dict]:
        conn = _get_db()
        rows = conn.execute(
            "SELECT * FROM research_actors WHERE project_id = ? ORDER BY id",
            (project_id,),
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_actor_by_name(self, project_id: int, name: str) -> dict | None:
        conn = _get_db()
        row = conn.execute(
            "SELECT * FROM research_actors WHERE project_id = ? AND name LIKE ?",
            (project_id, f"%{name}%"),
        ).fetchone()
        conn.close()
        return dict(row) if row else None

    # ------------------------------------------------------------------
    # Deadlines
    # ------------------------------------------------------------------

    def add_deadline(
        self,
        project_id: int,
        name: str,
        due_date: str | None = None,
        due_days_from_now: int | None = None,
        warning_days: int = 3,
        notes: str = "",
    ) -> int:
        """Add a deadline. Provide either due_date (YYYY-MM-DD) or due_days_from_now."""
        if due_date:
            dt = datetime.strptime(due_date, "%Y-%m-%d")
            due_at = dt.timestamp()
        elif due_days_from_now is not None:
            due_at = time.time() + due_days_from_now * 86400
        else:
            raise ValueError("Provide due_date or due_days_from_now")

        now = time.time()
        conn = _get_db()
        cur = conn.execute(
            "INSERT INTO research_deadlines "
            "(project_id, name, due_at, warning_days, status, notes, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, 'active', ?, ?, ?)",
            (project_id, name, due_at, warning_days, notes, now, now),
        )
        deadline_id = cur.lastrowid
        conn.commit()
        conn.close()

        due_str = datetime.fromtimestamp(due_at).strftime("%Y-%m-%d %H:%M")
        self._log_event(
            project_id, EventType.DEADLINE_SET, "system",
            f"Deadline set: '{name}' due {due_str} (warn {warning_days}d before)",
        )
        log.info(f"Deadline #{deadline_id} '{name}' added to project {project_id}, due {due_str}")
        return deadline_id

    def _get_deadlines(self, project_id: int) -> list[dict]:
        conn = _get_db()
        rows = conn.execute(
            "SELECT * FROM research_deadlines WHERE project_id = ? ORDER BY due_at",
            (project_id,),
        ).fetchall()
        conn.close()
        deadlines = []
        for r in rows:
            d = dict(r)
            d["due_date_str"] = datetime.fromtimestamp(d["due_at"]).strftime("%Y-%m-%d")
            d["days_remaining"] = int((d["due_at"] - time.time()) / 86400)
            deadlines.append(d)
        return deadlines

    def check_deadlines(self) -> list[dict]:
        """Check all active deadlines and update status.  Returns alerts."""
        now = time.time()
        conn = _get_db()
        rows = conn.execute(
            "SELECT * FROM research_deadlines WHERE status IN ('active', 'warned') ORDER BY due_at"
        ).fetchall()
        conn.close()

        alerts = []
        for row in rows:
            d = dict(row)
            days_left = (d["due_at"] - now) / 86400

            if days_left < 0:
                # Expired
                if d["status"] != "expired":
                    self._update_deadline_status(d["id"], "expired")
                    self._log_event(
                        d["project_id"], EventType.DEADLINE_EXPIRED, "system",
                        f"DEADLINE EXPIRED: '{d['name']}' was due {datetime.fromtimestamp(d['due_at']).strftime('%Y-%m-%d')}",
                    )
                    alerts.append({
                        "project_id": d["project_id"],
                        "deadline_id": d["id"],
                        "name": d["name"],
                        "urgency": "expired",
                        "days_overdue": abs(int(days_left)),
                        "message": f"Deadline '{d['name']}' has expired (overdue {abs(int(days_left))} days).",
                    })
            elif days_left <= d["warning_days"]:
                # Closing warning
                if d["status"] != "warned":
                    self._update_deadline_status(d["id"], "warned")
                    self._log_event(
                        d["project_id"], EventType.DEADLINE_WARNING, "system",
                        f"DEADLINE CLOSING: '{d['name']}' due in {int(days_left)} days",
                    )
                alerts.append({
                    "project_id": d["project_id"],
                    "deadline_id": d["id"],
                    "name": d["name"],
                    "urgency": "closing",
                    "days_remaining": int(days_left),
                    "message": f"Deadline '{d['name']}' is closing — {int(days_left)} days remaining.",
                })

        return alerts

    def _update_deadline_status(self, deadline_id: int, status: str):
        conn = _get_db()
        conn.execute(
            "UPDATE research_deadlines SET status=?, updated_at=? WHERE id=?",
            (status, time.time(), deadline_id),
        )
        conn.commit()
        conn.close()

    def complete_deadline(self, deadline_id: int):
        self._update_deadline_status(deadline_id, "completed")

    # ------------------------------------------------------------------
    # Event log
    # ------------------------------------------------------------------

    def _log_event(
        self,
        project_id: int,
        event_type: str,
        actor: str,
        description: str,
        old_state: str = "",
        new_state: str = "",
    ) -> int:
        conn = _get_db()
        cur = conn.execute(
            "INSERT INTO research_events "
            "(project_id, event_type, actor, description, old_state, new_state, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (project_id, event_type, actor, description, old_state, new_state, time.time()),
        )
        event_id = cur.lastrowid
        conn.commit()
        conn.close()
        return event_id

    def log_note(self, project_id: int, note: str, actor: str = "") -> int:
        """Log a freeform note to the event log."""
        return self._log_event(project_id, EventType.NOTE, actor, note)

    def log_email_sent(self, project_id: int, to: str, subject: str) -> int:
        return self._log_event(
            project_id, EventType.EMAIL_SENT, to,
            f"Email sent to {to}: '{subject}'",
        )

    def log_email_received(self, project_id: int, from_actor: str, summary: str) -> int:
        return self._log_event(
            project_id, EventType.EMAIL_RECEIVED, from_actor,
            f"Email received from {from_actor}: {summary}",
        )

    def get_events(self, project_id: int, limit: int = 50) -> list[dict]:
        """Return most recent events for a project, newest last."""
        conn = _get_db()
        rows = conn.execute(
            "SELECT * FROM research_events WHERE project_id = ? ORDER BY created_at DESC LIMIT ?",
            (project_id, limit),
        ).fetchall()
        conn.close()
        events = [dict(r) for r in rows]
        events.reverse()  # chronological order
        for e in events:
            e["created_at_str"] = datetime.fromtimestamp(e["created_at"]).strftime(
                "%Y-%m-%d %H:%M"
            )
        return events

    # ------------------------------------------------------------------
    # Context & formatting
    # ------------------------------------------------------------------

    def format_for_prompt(self) -> str:
        """Format all active research projects as context for the JARVIS system prompt."""
        projects = self.get_active_projects()
        if not projects:
            return "No active research operations."

        lines = ["RESEARCH OPERATIONS:"]
        for p in projects:
            state_label = STATE_LABELS.get(p["state"], p["state"])
            elapsed_h = int((time.time() - p["updated_at"]) / 3600)
            elapsed_str = f"{elapsed_h}h ago" if elapsed_h > 0 else "just now"
            lines.append(f"\n  [{p['id']}] {p['name']} — {state_label} (updated {elapsed_str})")

            # Pending actors
            actors = self.get_actors(p["id"])
            pending = [a for a in actors if a["status"] in ("PENDING", "CONTACTED")]
            waiting = [a for a in actors if a["status"] == "CONTACTED"]
            if waiting:
                names = ", ".join(a["name"] for a in waiting)
                lines.append(f"       Awaiting reply from: {names}")
            elif pending:
                names = ", ".join(a["name"] for a in pending)
                lines.append(f"       Not yet contacted: {names}")

            # Active deadlines
            deadlines = self._get_deadlines(p["id"])
            active_dl = [d for d in deadlines if d["status"] in ("active", "warned")]
            for dl in active_dl:
                dr = dl["days_remaining"]
                urgency = "⚠ CLOSING" if dl["status"] == "warned" else ""
                lines.append(
                    f"       Deadline '{dl['name']}': {dl['due_date_str']} "
                    f"({dr}d remaining) {urgency}"
                )

            if p["state"] == ProjectState.BLOCKED:
                lines.append("       *** PROJECT IS BLOCKED ***")

        return "\n".join(lines)

    def get_status_summary(self, project_id: int) -> str:
        """Brief one-paragraph status for voice / short display."""
        p = self.get_project(project_id)
        if not p:
            return "Project not found."

        state_label = STATE_LABELS.get(p["state"], p["state"])
        lines = [f"{p['name']}: {state_label}."]

        actors = p.get("actors", [])
        waiting_on = [a["name"] for a in actors if a["status"] == "CONTACTED"]
        if waiting_on:
            lines.append(f"Waiting on: {', '.join(waiting_on)}.")

        deadlines = p.get("deadlines", [])
        active_dl = [d for d in deadlines if d["status"] in ("active", "warned")]
        for dl in active_dl:
            dr = dl["days_remaining"]
            if dr < 0:
                lines.append(f"Deadline '{dl['name']}' has expired.")
            elif dr <= dl["warning_days"]:
                lines.append(f"Deadline '{dl['name']}' closes in {dr} days.")
            else:
                lines.append(f"Deadline '{dl['name']}' due {dl['due_date_str']} ({dr}d).")

        events = self.get_events(project_id, limit=3)
        if events:
            latest = events[-1]
            lines.append(f"Latest: {latest['description']} ({latest['created_at_str']})")

        return " ".join(lines)

    def format_log(self, project_id: int, limit: int = 20) -> str:
        """Chronological event log formatted for display."""
        p = self.get_project(project_id)
        if not p:
            return "Project not found."

        events = self.get_events(project_id, limit=limit)
        if not events:
            return f"No events logged for '{p['name']}'."

        lines = [f"Event log — {p['name']} ({len(events)} entries):"]
        for e in events:
            actor_str = f" [{e['actor']}]" if e["actor"] else ""
            lines.append(f"  {e['created_at_str']}{actor_str}  {e['description']}")
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Pending checks
    # ------------------------------------------------------------------

    def get_pending_items(self, project_id: int) -> dict:
        """Return a summary of what's pending and what's blocked."""
        p = self.get_project(project_id)
        if not p:
            return {}

        actors = p.get("actors", [])
        deadlines = p.get("deadlines", [])

        return {
            "state": p["state"],
            "state_label": STATE_LABELS.get(p["state"], p["state"]),
            "waiting_for_reply": [
                {"name": a["name"], "role": a["role"]}
                for a in actors if a["status"] == "CONTACTED"
            ],
            "not_yet_contacted": [
                {"name": a["name"], "role": a["role"]}
                for a in actors if a["status"] == "PENDING"
            ],
            "replied": [
                {"name": a["name"], "role": a["role"], "status": a["status"]}
                for a in actors if a["status"] in ("REPLIED", "ACCEPTED", "DECLINED")
            ],
            "deadlines_active": [
                {
                    "name": d["name"],
                    "due_date": d["due_date_str"],
                    "days_remaining": d["days_remaining"],
                    "status": d["status"],
                }
                for d in deadlines if d["status"] in ("active", "warned")
            ],
            "deadlines_expired": [
                {"name": d["name"], "due_date": d["due_date_str"]}
                for d in deadlines if d["status"] == "expired"
            ],
            "is_blocked": p["state"] == ProjectState.BLOCKED,
        }


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------

_manager: ResearchOpsManager | None = None


def get_manager() -> ResearchOpsManager:
    global _manager
    if _manager is None:
        _manager = ResearchOpsManager()
    return _manager


# ---------------------------------------------------------------------------
# Convenience top-level functions (used by server.py)
# ---------------------------------------------------------------------------

def research_ops_context_for_prompt() -> str:
    """Return research ops context to inject into JARVIS system prompt."""
    try:
        return get_manager().format_for_prompt()
    except Exception as e:
        log.warning(f"research_ops context error: {e}")
        return "Research ops unavailable."


def check_research_deadlines() -> list[dict]:
    """Check all research deadlines — called from background thread."""
    try:
        return get_manager().check_deadlines()
    except Exception as e:
        log.warning(f"Deadline check error: {e}")
        return []


def parse_ops_update_action(target: str) -> dict:
    """Parse [ACTION:OPS_UPDATE] target string into a structured command.

    Format: project_id ||| command:value ||| [command:value ...]
    Commands:
      transition:NEW_STATE
      actor_update:ActorName:STATUS
      log:EVENT_TYPE:description
      deadline:name:YYYY-MM-DD:warning_days
      note:free text
    """
    parts = [p.strip() for p in target.split("|||")]
    if not parts:
        return {"error": "Empty target"}

    result: dict = {}

    # First token is always project_id
    try:
        result["project_id"] = int(parts[0])
    except ValueError:
        result["error"] = f"Invalid project_id: {parts[0]}"
        return result

    result["commands"] = []
    for part in parts[1:]:
        if not part:
            continue
        if ":" in part:
            cmd, _, val = part.partition(":")
            result["commands"].append({"cmd": cmd.strip().lower(), "val": val.strip()})
        else:
            result["commands"].append({"cmd": "note", "val": part})

    return result


def execute_ops_update(target: str) -> str:
    """Execute an OPS_UPDATE action parsed from [ACTION:OPS_UPDATE] tag."""
    parsed = parse_ops_update_action(target)
    if "error" in parsed:
        return f"Ops update error: {parsed['error']}"

    mgr = get_manager()
    project_id = parsed["project_id"]
    results = []

    for command in parsed.get("commands", []):
        cmd = command["cmd"]
        val = command["val"]

        if cmd == "transition":
            success, trigger = mgr.transition(project_id, val.upper())
            if success:
                label = STATE_LABELS.get(val.upper(), val)
                results.append(f"State → {label}")
                if trigger:
                    results.append(f"Auto-trigger: {trigger}")
            else:
                results.append(f"Invalid transition to {val}")

        elif cmd == "actor_update":
            # val: "ActorName:STATUS" or "ActorName:STATUS:note"
            sub = val.split(":", 2)
            actor_name = sub[0].strip()
            status = sub[1].strip().upper() if len(sub) > 1 else None
            note = sub[2].strip() if len(sub) > 2 else None
            actor = mgr.get_actor_by_name(project_id, actor_name)
            if actor:
                mgr.update_actor(actor["id"], status=status, notes=note)
                results.append(f"{actor_name} → {status}")
            else:
                results.append(f"Actor '{actor_name}' not found")

        elif cmd == "log":
            # val: "EVENT_TYPE:description" or just "description"
            sub = val.split(":", 1)
            if len(sub) == 2 and sub[0].upper() in [e.value for e in EventType]:
                evt_type, desc = sub[0].upper(), sub[1]
            else:
                evt_type, desc = EventType.NOTE, val
            mgr._log_event(project_id, evt_type, "", desc)
            results.append(f"Logged: {desc[:60]}")

        elif cmd == "note":
            mgr.log_note(project_id, val)
            results.append(f"Note logged")

        elif cmd == "deadline":
            # val: "name:YYYY-MM-DD:warning_days" or "name:YYYY-MM-DD"
            sub = val.split(":")
            if len(sub) >= 2:
                dl_name = sub[0].strip()
                due_date = sub[1].strip()
                warning = int(sub[2]) if len(sub) > 2 else 3
                mgr.add_deadline(project_id, dl_name, due_date=due_date, warning_days=warning)
                results.append(f"Deadline '{dl_name}' set for {due_date}")
            else:
                results.append(f"Invalid deadline format: {val}")

        else:
            results.append(f"Unknown command: {cmd}")

    return "; ".join(results) if results else "No commands executed"


def execute_ops_status(target: str) -> str:
    """Return a status summary for [ACTION:OPS_STATUS] target."""
    mgr = get_manager()
    target = target.strip()

    # Target can be a project_id or project name fragment
    if target.isdigit():
        return mgr.get_status_summary(int(target))

    # Search by name
    projects = mgr.get_all_projects()
    match = next(
        (p for p in projects if target.lower() in p["name"].lower()), None
    )
    if match:
        return mgr.get_status_summary(match["id"])

    # If no argument, summarize all active projects
    active = mgr.get_active_projects()
    if not active:
        return "No active research operations."

    summaries = []
    for p in active:
        state_label = STATE_LABELS.get(p["state"], p["state"])
        summaries.append(f"{p['name']}: {state_label}")
    return ". ".join(summaries) + "."
