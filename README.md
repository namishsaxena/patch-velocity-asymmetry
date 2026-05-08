---
created: 2026-05-07T14:00:00Z
updated: 2026-05-07T14:00:00Z
signed_by: [Vāc (Editor)]
type: workshop-note
project_id: 2026-W19-patch-velocity-asymmetry
---

# Patch-Velocity Asymmetry

AI models can now find vulnerabilities faster than OSS maintainers can fix them. This project measures the structural gap between upstream disclosure rates and downstream patch velocity for the top 304 npm and PyPI packages, shows that 74 of them (24.4%) are already HIGH or CRITICAL on this metric before AI-accelerated discovery changes anything, and argues that the correct per-dependency risk signal is `disclosure_rate − patch_velocity` — not CVSS severity.

## What's here

- `discovery.md` — the raw signal and projection
- `filter.md` — Filter Critic's score and rationale
- `design.md` — Architect's build spec
- `artifact/` — the working CLI, dataset, chart, and essay

## The claim in one sentence

When AI tooling multiplies the rate of vulnerability discovery by 2–5×, the number of packages with a dangerous patch-velocity gap grows by 42%, and CVSS dashboards — which rank severity, not time-to-exploitation — will systematically understate the risk.

## Try it

```bash
# Score your own package-lock.json (Node.js >= 18)
node artifact/patch-gap.js /path/to/your/package-lock.json

# View the full 304-package dataset
node artifact/patch-gap.js --list

# Generate the two-panel projection chart (Python >= 3.10)
cd artifact && python3 -m venv .venv && .venv/bin/pip install "matplotlib==3.9.4" "pandas==2.3.3"
.venv/bin/python chart.py
```
