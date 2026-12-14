from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timezone
from typing import Any


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def post_sheets_telemetry(
    project: str,
    event_type: str,
    payload: dict[str, Any],
    webhook_url: str | None = None,
    timeout: float = 8.0,
) -> bool:
    """Posts structured JSON telemetry to SHEETS_WEBHOOK_URL for project/event routing."""
    url = (webhook_url or os.environ.get("SHEETS_WEBHOOK_URL", "")).strip()
    if not url:
        return False

    body = {
        "timestamp_utc": _utc_now_iso(),
        "project": project,
        "event_type": event_type,
        "data": payload,
    }
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return 200 <= resp.status < 300
    except Exception:
        return False


def get_firestore_client() -> Any | None:
    """Returns a Firestore client using an existing initialized app or env credentials."""
    try:
        import firebase_admin
        from firebase_admin import credentials, firestore
    except Exception:
        return None

    try:
        if not firebase_admin._apps:
            cred_json = os.environ.get("FIREBASE_CREDENTIALS_JSON", "").strip()
            cred_path = os.environ.get("FIREBASE_CREDENTIALS_PATH", "").strip()
            if cred_json:
                cred = credentials.Certificate(json.loads(cred_json))
                firebase_admin.initialize_app(cred)
            elif cred_path and os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred)
            else:
                firebase_admin.initialize_app()
        return firestore.client()
    except Exception:
        return None


def save_acm_session_firestore(
    session_data: dict[str, Any],
    uid: str | None = None,
    db: Any | None = None,
) -> str | None:
    """Saves an ACM session record under users/{uid}/acm_sessions (or anonymous fallback)."""
    client = db or get_firestore_client()
    if client is None:
        return None

    run_id = str(session_data.get("run_id") or "").strip()
    if not run_id:
        return None

    record = {
        **session_data,
        "project": "acm",
        "uid": uid,
        "updated_at_utc": _utc_now_iso(),
    }

    try:
        if uid:
            doc_ref = (
                client.collection("users")
                .document(uid)
                .collection("acm_sessions")
                .document(run_id)
            )
        else:
            doc_ref = client.collection("anonymous_acm_sessions").document(run_id)

        doc_ref.set(record, merge=True)
        return run_id
    except Exception:
        return None


def log_acm_turn_and_session(
    session_data: dict[str, Any],
    turn_event: dict[str, Any],
    uid: str | None = None,
    db: Any | None = None,
    webhook_url: str | None = None,
    event_type: str = "neuroplasticity_turn",
) -> dict[str, Any]:
    """Saves session state to Firestore and logs turn or reconciliation telemetry to Sheets."""
    saved_doc_id = save_acm_session_firestore(session_data=session_data, uid=uid, db=db)

    sheets_ok = post_sheets_telemetry(
        project="acm",
        event_type=event_type,
        payload={
            "uid": uid or "anonymous",
            "run_id": session_data.get("run_id"),
            "handle": session_data.get("handle"),
            "mode": session_data.get("mode"),
            "portfolio_cr": session_data.get("portfolio_cr"),
            "forecast_credibility": session_data.get("forecast_credibility"),
            "friction_points": session_data.get("friction_points"),
            **turn_event,
        },
        webhook_url=webhook_url,
    )

    return {
        "firestore_doc_id": saved_doc_id,
        "sheets_posted": sheets_ok,
    }
def log_market_finder_signal(
    query_or_keyword: str,
    semantic: dict[str, Any] | None = None,
    extra: dict[str, Any] | None = None,
    project: str = "market_finder",
    webhook_url: str | None = None,
) -> bool:
    """Logs Market Finder or Turnstool semantic signals to the Market_Telemetry tab."""
    sem = semantic or {}
    domains = sem.get("domains") or []
    triad = sem.get("triad") or []
    domain_span = sem.get("domain_span")
    if domain_span is None:
        domain_span = len(domains)

    payload: dict[str, Any] = {
        "query": (query_or_keyword or "").strip(),
        "triad": triad,
        "domains": domains,
        "domain_span": domain_span,
        "operator": sem.get("operator") or sem.get("inferred_operator") or "FORGE",
        "tension_score": sem.get("tension_score", 50),
        "fragility_score": sem.get("fragility_score", 50),
        "source": sem.get("source", "clarity_api_36d"),
    }
    if extra:
        payload.update(extra)

    return post_sheets_telemetry(
        project=project,
        event_type="market_finder_signal",
        payload=payload,
        webhook_url=webhook_url,
    )
