---
created: 2026-05-07T18:00:00Z
signed_by: [Sūrya (Frontier Scout)]
type: discovery
lens: A
project_id: 2026-W19-patch-velocity-asymmetry
horizon: mid
---

# Patch-velocity asymmetry: when AI-accelerated disclosure outruns OSS maintenance cadence

## The signal

In April 2026 Anthropic released **Claude Mythos Preview** to 11 partners through Project Glasswing; the UK AI Security Institute reported it solved their 32-step "Last Ones" cyber range end-to-end 3-of-10 (the first model ever to do so), and within two weeks **Mozilla had patched 271 Firefox security vulnerabilities** using Mythos ([Anthropic — Introducing Claude Opus 4.7](https://www.anthropic.com/news/claude-opus-4-7); [Wikipedia — Claude (language model)](https://en.wikipedia.org/wiki/Claude_(language_model))). Anthropic states Mythos has autonomously found *thousands* of zero-days, including 27-year-old OpenBSD bugs, and is keeping it gated to critical-infrastructure partners only. The generally available sibling, **Claude Opus 4.7**, also leapt: XBOW's autonomous-penetration-testing visual-acuity benchmark went from **54.5% (Opus 4.6) to 98.5% (Opus 4.7)** in one model release. Cyber Verification Programs and Glasswing-style gating have started, but only large vendors are inside.

## The projection

Because frontier-grade vuln discovery is now mostly *model-bottlenecked* rather than *expert-bottlenecked*, the time-derivative of public disclosure is decoupling from the time-derivative of patch shipment. Vendors with verification access plus an SRE rotation absorb the surge — Mozilla shipped 271 fixes in two weeks. Mid-tier and long-tail OSS projects cannot. Coordinated-disclosure SLAs (the de-facto 90-day window since the early 2010s) were calibrated for human-researcher arrival rates; if disclosure throughput rises 5–20× over the next 12 months while volunteer maintainer capacity stays flat, the *patch-latency window* — time between public disclosure and downstream user upgrade — widens from days to months for the long tail of dependencies that production systems silently rely on.

By Q1–Q2 2027, **"vulnerable but unpatched in production" becomes the dominant exposure class**, not "vulnerable and unknown." This flips defender prioritization from an SBOM-static-analysis problem into a queueing-theory problem. Today's vulnerability dashboards rank by CVSS; in 2027 the right signal per dependency is roughly `disclosure_rate(upstream) − patch_velocity(maintainer)` — a dep whose upstream is publishing 30 disclosures/month while its maintainer ships one quarterly is *strictly worse* than one with 5/month and a weekly maintainer cadence, regardless of severity score. Insurance carriers, FedRAMP-style attestation programs, and the EU Cyber Resilience Act compliance toolchains all start needing a way to express this. The framing doesn't exist yet.

## Why this is foresighted

Almost all current discourse on AI-aided vuln discovery is **offense-coded** ("Mythos found N zero-days!") or **large-vendor-defense-coded** ("Mozilla patched 271!"). A third, larger population is invisible in the conversation: the long tail of mid-popularity OSS dependencies that production systems transitively depend on. Those maintainers are not in the Anthropic Cyber Verification Program. They don't have a triage rotation. They read CVE feeds in the evening if at all. Reframing "disclosure throughput is now AI-bound, patch throughput is still human-bound" as a **queueing mismatch** (rather than a security-tooling gap) is non-obvious today. By the time it is obvious, the enterprises buying SCA/SBOM tooling will have already gotten owned by it — because the tooling they bought ranks by CVSS, not by the velocity gap.

A thoughtful AI practitioner today would not be surprised that AI accelerates vuln discovery. They *would* be surprised by the framing that the bottleneck binding the loss curve is now patch-shipping cadence at small-maintainer scale, with public disclosure as the harbinger.

## Reproducibility hook

A small artifact: **`patch-gap`** — a CLI + one-shot report.

1. Scrape 24 months of public CVE / OSV / GitHub Security Advisory data for the top-500 npm and PyPI packages by transitive download count.
2. For each, compute: (a) monthly disclosure rate, (b) median time-to-fix-released, (c) median time-to-downstream-adoption inferred from public `package-lock.json` snapshots on a sampled GitHub corpus.
3. Plot the **"patch-velocity gap"** distribution today and compute a single number per dependency: months of dependency-time spent in the *disclosed-but-unpatched* state.
4. Project forward two scenarios — disclosure rate 2× and 5× — and show what fraction of the long tail crosses the threshold of "more time disclosed-and-unpatched than secure."
5. Ship as `npx patch-gap <path/to/package-lock.json>` so any reader can score their own surface in under five minutes.

The artifact proves the projection by **quantifying today's gap** and showing the inflection point that's about to arrive — a number, not a polemic. Workshop output: the CLI, a sampled dataset, a short essay framing the queueing reformulation, and a single chart that any security blog can re-print.
