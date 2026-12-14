from __future__ import annotations

import time
from typing import Any

from app import classify_via_clarity
from telemetry_sync import log_market_finder_signal

SIGNAL_BATCH: list[dict[str, str]] = [
    # Turnstool swivel chair categories & positioning
    {
        "project": "turnstool",
        "category": "Executive",
        "keyword": "ergonomic leather executive swivel chair for home office",
    },
    {
        "project": "turnstool",
        "category": "Residential",
        "keyword": "rounded bouclé accent swivel chair for living room",
    },
    {
        "project": "turnstool",
        "category": "Studio",
        "keyword": "compact armless studio task swivel chair for creative workspace",
    },
    {
        "project": "turnstool",
        "category": "Outdoor",
        "keyword": "all-weather woven patio swivel lounge chair",
    },
    # Market Finder emerging cross-domain signals
    {
        "project": "market_finder",
        "category": "Energy & Compute",
        "keyword": "small modular nuclear reactors powering hyperscale AI data centers",
    },
    {
        "project": "market_finder",
        "category": "Longevity & Biometrics",
        "keyword": "continuous metabolic telemetry and intermittent fasting wearables",
    },
    {
        "project": "market_finder",
        "category": "Macro & Geopolitics",
        "keyword": "sovereign debt refinancing and reshoring industrial supply chains",
    },
    {
        "project": "market_finder",
        "category": "Semantic Software",
        "keyword": "cross-domain knowledge graphs and autonomous workflow agents",
    },
]


def run_batch(items: list[dict[str, str]], pause_seconds: float = 0.5) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for idx, item in enumerate(items, start=1):
        kw = item["keyword"]
        proj = item["project"]
        cat = item["category"]

        sem = classify_via_clarity(kw)
        logged = log_market_finder_signal(
            query_or_keyword=kw,
            semantic=sem,
            extra={
                "keyword": kw,
                "category": cat,
                "batch_index": idx,
            },
            project=proj,
        )

        domains = sem.get("domains") or []
        summary = {
            "index": idx,
            "project": proj,
            "category": cat,
            "keyword": kw,
            "triad": sem.get("triad") or [],
            "domains": domains,
            "domain_span": len(domains),
            "operator": sem.get("operator", "FORGE"),
            "tension": sem.get("tension_score", 50),
            "fragility": sem.get("fragility_score", 50),
            "logged": logged,
        }
        results.append(summary)
        print(
            f"[{idx}/{len(items)}] ({proj} | {cat}) "
            f"op={summary['operator']} span={summary['domain_span']} "
            f"T={summary['tension']} F={summary['fragility']} "
            f"domains={summary['domains']} -> logged={logged}"
        )
        if idx < len(items) and pause_seconds > 0:
            time.sleep(pause_seconds)

    return results


if __name__ == "__main__":
    run_batch(SIGNAL_BATCH)
