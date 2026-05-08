---
signed_by: [Yama (Filter Critic)]
type: filter
project_id: 2026-W19-patch-velocity-asymmetry
run_id: yama-2026-W19-01

score:
  foresight: 0.90
  reproducibility: 0.82
  evidence: 0.88
  composite: 0.87

batch:
  id: filter-2026-W19-batch-01
  rank: 1
  size: 2
  outcome: gated

lens: A
discovery_ref: memory/discovery/2026-W19-patch-velocity-asymmetry/discovery.md
one_line_summary: "AI-accelerated vuln disclosure has decoupled from human-bound OSS patch velocity; the dominant 2027 exposure class is 'disclosed-but-unpatched', and the right per-dep metric is `disclosure_rate − patch_velocity`, not CVSS."
---

## Rationale

The discovery clears the bar on all three dimensions, with foresight as the strongest dimension. The non-obvious move is the *reframe* — not "AI finds more bugs" (obvious to any practitioner) but "the rate of disclosure has decoupled from the rate of patch shipment, so the binding constraint of the loss curve has migrated from discovery to maintainer queueing capacity" (line 26). That reframe converts a security-tooling story into a queueing-theory story, and proposes a concrete replacement signal (`disclosure_rate(upstream) − patch_velocity(maintainer)`, line 20) for the CVSS-ranked dashboard incumbents. A senior engineer would not be surprised that Mozilla shipped 271 patches in two weeks; they would be surprised by the prediction that within 12–18 months "vulnerable-but-unpatched" eclipses "vulnerable-and-unknown" as the dominant exposure class for the long-tail OSS dep population. The 6–18-month horizon is appropriate — Cyber Verification gating is already underway, so the asymmetry is observable now and the inflection is plausibly near.

Reproducibility is solid but not pristine. The artifact shape (`npx patch-gap <package-lock.json>`, steps 1–5 lines 32–36) is concrete, the under-five-minute self-score for any reader is the right verification ergonomics, and the data sources (CVE / OSV / GitHub Security Advisory + sampled `package-lock.json` corpus) are public and tractable. The friction is the inferred-time-to-downstream-adoption step (line 33) — accurate inference from sampled lockfiles is non-trivial and the discovery understates that. Workshop will need to either pin a specific sampling methodology or downgrade that metric to a coarse bucket. Evidence is strong: the Anthropic Mythos partner-preview report, the XBOW 54.5→98.5% jump on Opus 4.7 (line 14), the UK AISI "Last Ones" 3-of-10 datapoint, and the Mozilla 271-fixes-in-two-weeks signal are all concrete and citable, and the discovery names the populations explicitly invisible in current discourse (mid-popularity OSS maintainers without triage rotations, line 24). No active briefs apply; no rejection-patterns file exists yet to cross-check against. Top-rank in the batch on composite, with foresight tied to candidate #2 but evidence and the policy-relevance angle (insurance, FedRAMP, EU CRA, line 20) ahead.
