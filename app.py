from __future__ import annotations

import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from typing import Any
from flask import Flask, jsonify, render_template, request
from telemetry_sync import log_acm_turn_and_session
import json
import os
import urllib.request


app = Flask(__name__)

CLARITY_API_BASE = os.getenv("CLARITY_API_BASE", "https://contextfinder.johnfeier.com").rstrip("/")



def classify_via_clarity(text: str, timeout: float = 8.0) -> dict[str, Any]:
    """Extracts a 3-noun triad and 36-domain coordinates from clarity-api with safe local fallback."""
    cleaned = (text or "").strip()
    if not cleaned:
        return {"source": "fallback", "triad": [], "domains": [], "operator": "FORGE", "tension_score": 50}
    try:
        req1 = urllib.request.Request(
            f"{CLARITY_API_BASE}/extract-triad",
            data=json.dumps({"text": cleaned}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req1, timeout=timeout) as resp1:
            triad_data = json.loads(resp1.read().decode("utf-8"))
        nouns = triad_data.get("nouns") or []
        if len(nouns) < 3:
            raise ValueError("Incomplete triad returned")

        req2 = urllib.request.Request(
            f"{CLARITY_API_BASE}/batch-triads",
            data=json.dumps({"triads": [nouns[:3]]}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req2, timeout=timeout) as resp2:
            batch_data = json.loads(resp2.read().decode("utf-8"))
        row = (batch_data.get("matrix") or [{}])[0]
        return {
            "source": "clarity_api_36d",
            "triad": nouns[:3],
            "domains": row.get("domains") or [],
            "operator": row.get("inferred_operator") or "FORGE",
            "tension_score": row.get("tension_score", 50),
            "fragility_score": row.get("fragility_score", 50),
        }
    except Exception:
        return {"source": "fallback", "triad": [], "domains": [], "operator": "FORGE", "tension_score": 50}

# --- Curated Sample Sequence: 1 Event/Year + Inflections -> 2026 Gate -> Live Post-2026 ---
TIMELINE_STEPS: list[dict[str, Any]] = [
    {
        "step_id": "1788_inflection",
        "year": 1788,
        "kind": "inflection",
        "arc": "Founding -> Expansion",
        "title": "1788 Election & Federal Launch",
        "dispatch": "A fragile union faces war debts, weak credit, and rival visions of federal power vs. state autonomy.",
        "canonical_choice": "A",
        "options": [
            {"key": "A", "label": "Consolidate federal credit & central institutions", "fp": 0, "odds": 1.5, "rarity": 0.35},
            {"key": "B", "label": "Keep fiscal power decentralized in the states", "fp": 14, "odds": 2.1, "rarity": 0.65},
            {"key": "C", "label": "Split debt assumption via regional capital compromise", "fp": 6, "odds": 1.8, "rarity": 0.50},
            {"key": "D", "label": "Default on domestic certificates & reset currency", "fp": 24, "odds": 3.0, "rarity": 0.85},
            {"key": "E", "label": "Other (Custom AI Move)", "fp": 12, "odds": 2.5, "rarity": 0.78},
        ],
    },
    {
        "step_id": "1789_micro",
        "year": 1789,
        "kind": "annual_micro",
        "arc": "Founding",
        "title": "1789 Annual Check: First Tariff & Revenue Act",
        "dispatch": "The new Congress needs immediate revenue without sparking merchant or frontier revolt.",
        "canonical_choice": "A",
        "options": [
            {"key": "A", "label": "Pass moderate revenue tariffs to fund federal operations", "fp": 0, "odds": 1.4, "rarity": 0.30},
            {"key": "B", "label": "Rely solely on voluntary state requisitions", "fp": 12, "odds": 2.3, "rarity": 0.70},
            {"key": "C", "label": "Tax western whiskey & domestic goods immediately", "fp": 8, "odds": 1.9, "rarity": 0.55},
            {"key": "D", "label": "Sell western public lands in bulk to foreign syndicates", "fp": 18, "odds": 2.8, "rarity": 0.82},
            {"key": "E", "label": "Other (Custom AI Move)", "fp": 10, "odds": 2.4, "rarity": 0.76},
        ],
    },
    {
        "step_id": "1932_inflection",
        "year": 1932,
        "kind": "inflection",
        "arc": "Industrialization -> Regulation",
        "title": "1932 Election: Depression & Market Collapse",
        "dispatch": "Bank failures and 25% unemployment test whether markets self-correct or federal guardrails take over.",
        "canonical_choice": "A",
        "options": [
            {"key": "A", "label": "Enforce banking guardrails, deposit insurance & federal relief", "fp": 0, "odds": 1.5, "rarity": 0.35},
            {"key": "B", "label": "Let debt and weak banks liquidate without federal intervention", "fp": 22, "odds": 2.4, "rarity": 0.72},
            {"key": "C", "label": "Patch liquidity with temporary credit loans only", "fp": 10, "odds": 1.9, "rarity": 0.55},
            {"key": "D", "label": "Nationalize major banks and heavy industry outright", "fp": 26, "odds": 3.2, "rarity": 0.88},
            {"key": "E", "label": "Other (Custom AI Move)", "fp": 14, "odds": 2.6, "rarity": 0.80},
        ],
    },
    {
        "step_id": "2008_inflection",
        "year": 2008,
        "kind": "inflection",
        "arc": "Services -> Automation",
        "title": "2008 Election: Housing Leverage & Credit Freeze",
        "dispatch": "Securitized mortgage debt freezes global credit; policymakers weigh emergency backstops vs. strict restructuring.",
        "canonical_choice": "C",
        "options": [
            {"key": "A", "label": "Break up major financial institutions immediately", "fp": 16, "odds": 2.3, "rarity": 0.68},
            {"key": "B", "label": "Allow unassisted bankruptcy across major investment banks", "fp": 25, "odds": 2.9, "rarity": 0.84},
            {"key": "C", "label": "Stabilize credit via emergency liquidity backstops & stimulus", "fp": 0, "odds": 1.6, "rarity": 0.40},
            {"key": "D", "label": "Direct household debt jubilee funded by Treasury issuance", "fp": 20, "odds": 3.1, "rarity": 0.86},
            {"key": "E", "label": "Other (Custom AI Move)", "fp": 12, "odds": 2.5, "rarity": 0.78},
        ],
    },
    {
        "step_id": "2026_pivot",
        "year": 2026,
        "kind": "pivot",
        "arc": "Automation -> 2026 Regime Pivot",
        "title": "2026 Pivot: Sovereign Debt, Grid Bottlenecks & AI Labor Shift",
        "dispatch": "Entering 2026, mounting fiscal debt, regional power-grid constraints, and rapid AI workflow automation test whether institutional rules adapt smoothly or fracture.",
        "canonical_choice": "A",
        "options": [
            {"key": "A", "label": "Pair grid & industrial permitting reform with targeted fiscal discipline", "fp": 0, "odds": 1.6, "rarity": 0.42},
            {"key": "B", "label": "Lean on open-ended deficit stimulus & emergency liquidity", "fp": 16, "odds": 2.2, "rarity": 0.66},
            {"key": "C", "label": "Impose sweeping tariffs & industrial controls without grid upgrades", "fp": 18, "odds": 2.5, "rarity": 0.75},
            {"key": "D", "label": "Freeze structural regulation & let market cycles clear unassisted", "fp": 22, "odds": 2.8, "rarity": 0.82},
            {"key": "E", "label": "Other (Custom AI Move)", "fp": 12, "odds": 2.6, "rarity": 0.80},
        ],
    },
]

LIVE_POST_2026_MARKETS: list[dict[str, Any]] = [
    {
        "market_id": "mkt_2027_grid_rate_caps",
        "window": "Post-2026 Live Political/Economic",
        "title": "Data-Center Power Squeeze & Residential Rate Protections",
        "question": "Will at least two major U.S. utility jurisdictions enact explicit residential rate-protection rules against AI data-center load growth before mid-2027?",
        "odds": 1.9,
        "rarity": 0.58,
        "lock_minutes": 60,
        "criteria": "Formal state PUC tariff or legislative rate-cap rule enacted in >=2 high-load states.",
    },
    {
        "market_id": "mkt_2027_fed_productivity_cut",
        "window": "Post-2026 Live Political/Economic",
        "title": "AI Productivity vs. Sticky Services Inflation",
        "question": "Will the Federal Reserve execute at least two 25bps rate cuts while core services inflation stays above 2.8%?",
        "odds": 2.4,
        "rarity": 0.74,
        "lock_minutes": 60,
        "criteria": "Official FOMC rate decisions paired with BLS Core Services CPI print.",
    },
    {
        "market_id": "mkt_2027_white_collar_retrain_bill",
        "window": "Post-2026 Live Political/Economic",
        "title": "White-Collar Automation & Federal Transition Policy",
        "question": "Will Congress pass bipartisan funding specifically tied to AI-displaced white-collar workforce transition before the 2028 primary season?",
        "odds": 3.1,
        "rarity": 0.85,
        "lock_minutes": 60,
        "criteria": "Enacted federal statute with dedicated appropriation line item.",
    },
]


@dataclass
class ActiveBet:
    bet_id: str
    market_id: str
    title: str
    side: str
    stake_cr: float
    odds: float
    rarity: float
    confidence: float
    lock_at_iso: str
    status: str = "open"  # open | locked | settled | reversed
    custom_thesis: str = ""


@dataclass
class GameSession:
    run_id: str
    handle: str
    mode: str  # keep_it_real | build_your_own
    step_index: int = 0
    portfolio_cr: float = 1000.0
    forecast_credibility: float = 50.0
    friction_points: int = 0
    history_correct: int = 0
    history_total: int = 0
    reconciled_2026: bool = False
    gate_summary: dict[str, Any] = field(default_factory=dict)
    choice_log: list[dict[str, Any]] = field(default_factory=list)
    bets: dict[str, ActiveBet] = field(default_factory=dict)
    settled_future_count: int = 0
    best_call: str = "None yet"
    biggest_miss: str = "None yet"


SESSIONS: dict[str, GameSession] = {}
LEADERBOARD: list[dict[str, Any]] = []


def evaluate_e_other(raw_text: str) -> dict[str, Any]:
    """Lightweight deterministic guardrail & rarity scorer for local playtesting."""
    cleaned = (raw_text or "").strip()
    if len(cleaned) < 12 or len(cleaned.split()) < 3:
        return {
            "accepted": False,
            "reason": "Too brief or vague. Specify a concrete political/economic lever and expected outcome.",
        }
    rarity = min(0.92, round(0.68 + min(len(cleaned), 120) / 500.0, 2))
    odds = round(1.8 + rarity * 1.8, 2)
    fp_added = 12 if any(w in cleaned.lower() for w in ("tax", "debt", "regulate", "tariff", "grid", "reserve")) else 18
    
    sem = classify_via_clarity(cleaned)
    if len(sem.get("domains") or []) >= 3:
       rarity = min(0.95, round(rarity + 0.04, 2))
       odds = round(1.8 + rarity * 1.8, 2)
    return {
       "accepted": True,
       "rarity": rarity,
       "odds": odds,
       "fp_added": fp_added,
       "summary": cleaned,
       "semantic": sem,
   }
 


def compute_cps(s: GameSession) -> dict[str, float]:
    """Compute Composite Perspective Score (CPS)."""
    fc = s.forecast_credibility
    if s.history_total > 0:
        raw_hm = (s.history_correct / s.history_total) * 100.0
    else:
        raw_hm = 75.0
    fp_penalty = min(35.0, s.friction_points * 0.7) if s.mode == "build_your_own" else 0.0
    hm = max(0.0, min(100.0, round(raw_hm - fp_penalty, 2)))

    ce = max(0.0, min(100.0, round((s.portfolio_cr / 2000.0) * 100.0, 2)))
    sf = min(1.0, round(0.50 + 0.10 * s.settled_future_count, 2))
    base = (0.45 * fc) + (0.30 * hm) + (0.25 * ce)
    cps = round(base * sf, 2)
    return {"fc": round(fc, 2), "hm": hm, "ce": ce, "sf": sf, "cps": cps}


def serialize_session(s: GameSession) -> dict[str, Any]:
    in_history = s.step_index < len(TIMELINE_STEPS)
    current_step = TIMELINE_STEPS[s.step_index] if in_history else None
    scores = compute_cps(s)
    pending_count = sum(1 for b in s.bets.values() if b.status in ("open", "locked"))
    return {
        "run_id": s.run_id,
        "handle": s.handle,
        "mode": s.mode,
        "phase": "historical_gauntlet" if in_history else ("reconciliation_gate" if not s.reconciled_2026 else "post_2026_live"),
        "current_step": current_step,
        "step_index": s.step_index,
        "total_steps": len(TIMELINE_STEPS),
        "portfolio_cr": round(s.portfolio_cr, 2),
        "forecast_credibility": round(s.forecast_credibility, 2),
        "friction_points": s.friction_points,
        "history_correct": s.history_correct,
        "history_total": s.history_total,
        "reconciled_2026": s.reconciled_2026,
        "gate_summary": s.gate_summary,
        "choice_log": s.choice_log,
        "live_markets": LIVE_POST_2026_MARKETS if s.reconciled_2026 else [],
        "bets": [asdict(b) for b in s.bets.values()],
        "pending_count": pending_count,
        "scores": scores,
        "best_call": s.best_call,
        "biggest_miss": s.biggest_miss,
    }


@app.route("/")
def index() -> str:
    return render_template("index.html")


@app.route("/api/start", methods=["POST"])
def api_start() -> Any:
    body = request.get_json(force=True)
    handle = (body.get("handle") or "@player").strip()
    mode = body.get("mode") if body.get("mode") in ("keep_it_real", "build_your_own") else "keep_it_real"
    run_id = uuid.uuid4().hex[:6].upper()
    session = GameSession(run_id=run_id, handle=handle, mode=mode)
    SESSIONS[run_id] = session
    return jsonify(serialize_session(session))


@app.route("/api/choose", methods=["POST"])
def api_choose() -> Any:
    body = request.get_json(force=True)
    s = SESSIONS.get(body.get("run_id", ""))
    if not s or s.step_index >= len(TIMELINE_STEPS):
        return jsonify({"error": "Invalid session or historical phase complete."}), 400

    step = TIMELINE_STEPS[s.step_index]
    key = body.get("key", "A")
    stake = float(body.get("stake_cr", 50))
    confidence = max(0.1, min(1.0, float(body.get("confidence", 0.5))))
    custom_text = body.get("custom_text", "")

    if stake < 0 or stake > s.portfolio_cr:
        return jsonify({"error": "Stake exceeds available CR."}), 400

    opt = next((o for o in step["options"] if o["key"] == key), step["options"][0])
    odds = opt["odds"]
    rarity = opt["rarity"]
    fp_added = opt["fp"]
    label = opt["label"]

    if key == "E":
        eval_res = evaluate_e_other(custom_text)
        if not eval_res["accepted"]:
            return jsonify({"error": eval_res["reason"]}), 400
        odds = eval_res["odds"]
        rarity = eval_res["rarity"]
        fp_added = eval_res["fp_added"]
        label = f"E: {eval_res['summary']}"

    s.history_total += 1
    if s.mode == "keep_it_real":
        hit = key == step["canonical_choice"]
        if hit:
            s.history_correct += 1
            cr_delta = round(stake * (odds - 1.0), 2)
            fc_delta = round((1.5 + rarity * confidence * 8.0) * 0.6, 2)
            s.best_call = f"{step['year']} {label} (+{fc_delta} FC)"
        else:
            cr_delta = round(-stake, 2)
            relief = max(0.15, 1.15 - 0.90 * rarity)
            fc_delta = round(-4.0 * confidence * relief * 0.6, 2)
            s.biggest_miss = f"{step['year']} {label} ({fc_delta} FC)"
    else:
        s.history_correct += 1
        s.friction_points += fp_added
        cr_delta = round(stake * (odds - 1.0) * 0.75, 2)
        fc_delta = round((1.2 + rarity * confidence * 6.0) * 0.5, 2)
        s.best_call = f"{step['year']} {label} (+{fp_added} FP)"

    s.portfolio_cr = max(50.0, round(s.portfolio_cr + cr_delta, 2))
    s.forecast_credibility = max(0.0, min(100.0, round(s.forecast_credibility + fc_delta, 2)))
    s.choice_log.append({
        "step_index": s.step_index,
        "year": step["year"],
        "title": step["title"],
        "choice": key,
        "label": label,
        "fp_added": fp_added if s.mode == "build_your_own" else 0,
        "cr_delta": cr_delta,
        "fc_delta": fc_delta,
    })
    s.step_index += 1
    sync_status = log_acm_turn_and_session(
        session_data=serialize_session(s),
        turn_event=s.choice_log[-1],
        uid=body.get("uid"),
    )
    return jsonify(serialize_session(s))

@app.route("/api/reconcile", methods=["POST"])
def api_reconcile() -> Any:
    body = request.get_json(force=True)
    s = SESSIONS.get(body.get("run_id", ""))
    if not s:
        return jsonify({"error": "Unknown run_id."}), 404

    if s.mode == "keep_it_real":
        s.reconciled_2026 = True
        s.gate_summary = {"outcome": "Auto-Pass (Canonical Track)", "cr_tax": 0.0, "fc_delta": 0.0}
        return jsonify(serialize_session(s))

    fp = s.friction_points
    if fp <= 15:
        s.forecast_credibility = min(100.0, round(s.forecast_credibility + 4.0, 2))
        s.reconciled_2026 = True
        s.gate_summary = {"outcome": f"Clean Pass ({fp} FP)", "cr_tax": 0.0, "fc_delta": 4.0}
    elif fp <= 40:
        tax_rate = max(0.05, min(0.45, (fp - 15) * 0.012))
        raw_tax = round(s.portfolio_cr * tax_rate, 2)
        actual_tax = min(raw_tax, max(0.0, round(s.portfolio_cr - 100.0, 2)))
        fc_trim = -round(1.0 + (fp - 15) * 0.24, 2)
        s.portfolio_cr = round(s.portfolio_cr - actual_tax, 2)
        s.forecast_credibility = max(0.0, round(s.forecast_credibility + fc_trim, 2))
        s.reconciled_2026 = True
        s.gate_summary = {"outcome": f"Taxed Pass ({fp} FP)", "cr_tax": actual_tax, "fc_delta": fc_trim}
    else:
        flagged = sorted(s.choice_log, key=lambda c: c.get("fp_added", 0), reverse=True)[:2]
        s.gate_summary = {
            "outcome": f"Rollback Required ({fp} FP > 40)",
            "flagged_turns": flagged,
        }
    return jsonify(serialize_session(s))

@app.route("/api/rollback", methods=["POST"])
def api_rollback() -> Any:
    """Reset back to a flagged historical turn for replay."""
    body = request.get_json(force=True)
    s = SESSIONS.get(body.get("run_id", ""))
    target_idx = int(body.get("step_index", 0))
    if not s or target_idx < 0 or target_idx >= len(TIMELINE_STEPS):
        return jsonify({"error": "Invalid rollback target."}), 400

    kept = [c for c in s.choice_log if c["step_index"] < target_idx]
    s.choice_log = kept
    s.step_index = target_idx
    s.friction_points = sum(c.get("fp_added", 0) for c in kept)
    s.portfolio_cr = round(1000.0 + sum(c.get("cr_delta", 0.0) for c in kept), 2)
    s.forecast_credibility = round(50.0 + sum(c.get("fc_delta", 0.0) for c in kept), 2)

    return jsonify(serialize_session(s))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
