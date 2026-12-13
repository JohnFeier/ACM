# ACM — Local Playtest Prototype

Local Python/Flask playtest build for a political and economic cycle simulation and prediction game:
- **1788–2026 Gauntlet:** 1 micro-event per year between major inflection points, with A–E choices (including custom `E. Other` inputs) and two starting modes (*"Let's keep it real!"* vs. *"Build your own American history."*).
- **2026 Reconciliation Gate:** Evaluates Friction Points (`FP`) for Clean Pass (`0–15 FP`), Taxed Pass (`16–40 FP` with a `100 CR` bankroll floor and `FC` trim), or Forced Rollback (`41+ FP`).
- **Post-2026 Live Political & Economic Markets:** Supports pre-lock bet reversal, `Credits (CR)` escrow, and rarity/confidence-weighted `Forecast Credibility (FC)`.

## Run Locally
```bash
py -m pip install flask
py app.py
