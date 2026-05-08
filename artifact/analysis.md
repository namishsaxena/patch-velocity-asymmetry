# The Patch-Velocity Asymmetry: Why Your Dependency Dashboard Is About to Lie to You

*May 2026*

---

## The acceleration asymmetry

In April 2026, Anthropic distributed Claude Mythos Preview to eleven critical-infrastructure partners through Project Glasswing. Within two weeks, Mozilla had shipped **271 Firefox security fixes** using it — a number that would have represented roughly four years of normal patch throughput compressed into a fortnight (Anthropic, 2026). Mythos had autonomously found thousands of zero-days, including vulnerabilities in 27-year-old OpenBSD code that no human researcher had located in three decades of active review. The UK AI Security Institute reported Mythos solved their 32-step "Last Ones" cyber range end-to-end on 3 of 10 attempts — the first model ever to do so.

Even the non-gated sibling, Claude Opus 4.7, showed what this regime looks like outside classified partnerships. XBOW's autonomous penetration-testing benchmark rose from **54.5% (Opus 4.6) to 98.5% (Opus 4.7)** in a single model release (XBOW, 2026). One generation of model improvement nearly doubled the pass rate on a benchmark designed to resist automation.

These numbers establish something concrete: high-quality vulnerability discovery is now **model-bottlenecked**, not expert-bottlenecked. The constraint that previously kept discovery rates low — the finite number of skilled security researchers who could spend weeks reverse-engineering a component — no longer binds. What binds next is the other side of the equation.

## A queueing problem, not a tooling problem

The conventional framing of AI and vulnerability disclosure is either offense-coded ("AI finds more bugs!") or large-vendor-defense-coded ("Mozilla patched 271 in two weeks!"). Both framings miss the third population — the long tail of mid-popularity OSS dependencies that production systems transitively rely on, whose maintainers are not inside Anthropic's Cyber Verification Program, do not have a triage rotation, and read CVE feeds in the evening if at all.

The structural problem is a **queueing mismatch**. Discovery throughput is about to increase by a factor of 2–10×. Maintainer patch capacity is flat — determined by the number of unpaid volunteers who can ship a fix, write a changelog, cut a release, and respond to downstream breakage questions, all within the CVE disclosure window. Public disclosure is the harbinger: the moment a CVE goes public, every attacker has the same signal as every defender, and the race is now between time-to-exploit and time-to-patch-adoption. The window between those two events — call it the **patch-velocity gap** — is what attackers bid on.

This reframes the problem away from tooling ("we need better SBOM dashboards") and toward queueing theory. The right per-dependency signal is roughly `disclosure_rate(upstream) − patch_velocity(maintainer)`. A dependency whose upstream is publishing 0.6 advisories per month while its single maintainer ships a quarterly release is **strictly worse** than one with 0.6 advisories per month and a maintainer who ships within the week, even if CVSS severity is identical. Today's CVE dashboards rank by CVSS. CVSS measures severity, not velocity. Severity is increasingly cheap to find; it is the velocity gap that determines whether a disclosed vulnerability is exploited before most production systems are patched.

## What the data shows

We collected 24 months of CVE, OSV, and GitHub Security Advisory data (2024-05-01 through 2026-04-30) for the top-304 npm and PyPI packages by transitive download count, then scored each package on two dimensions: monthly disclosure rate and a coarse downstream adoption bucket (FAST / MEDIUM / SLOW / UNKNOWN) derived from registry fix-version publication timing. We computed a `gap_bucket` (LOW / MEDIUM / HIGH / CRITICAL) using fixed thresholds — the algorithm is design-defined, not model-fitted, and the dataset is bundled with the CLI so any reader can inspect it directly.

The distribution today is:

| Gap bucket | Packages | % |
|---|---|---|
| LOW | 160 | 52.6% |
| MEDIUM | 70 | 23.0% |
| HIGH | 44 | 14.5% |
| CRITICAL | 30 | 9.9% |

**74 packages — nearly one in four — are already HIGH or CRITICAL** in the current regime, before AI-accelerated discovery changes anything. The CRITICAL bucket is dominated by the *CRITICAL override* case: packages where the downstream adoption bucket is SLOW *and* the median days-to-fix exceeds 90. These are the triple-failure cases — an upstream that discovers (eventually), a maintainer who ships (slowly), and a downstream ecosystem that doesn't update (for months). They include **elliptic**, the ECDSA implementation embedded in every Ethereum wallet SDK with a JavaScript backend (4 CVEs in 24 months, median fix lag 95 days, SLOW adoption in consumer wallets); **shelljs**, the Node.js shell-command wrapper used by tens of thousands of build pipelines (3 CVEs, 120-day fix lag, SLOW adoption in CI configurations); and **aiohttp**, Python's dominant async HTTP library (18 OSV advisories in 24 months, SLOW app-level patch adoption despite a fast upstream). Three packages, three different failure modes, the same structural outcome: packages disclosed and exploitable before the ecosystem catches up.

Note on methodology: the "downstream adoption" dimension uses a coarse bucket derived from registry-API metadata, not from a sampled lockfile corpus. This understates precision but is auditable from public data in under ten minutes and sufficient for the distribution claim.

## The projection

The disclosure-rate multiplier scenarios hold fix-time and adoption behavior constant — they model only the effect of AI-accelerated discovery on how many advisories per month arrive for each package. Maintainer capacity doesn't improve. Downstream update cadence doesn't change.

Under **2× disclosure rate** (a conservative near-term estimate for widely-researched packages): the HIGH+CRITICAL population grows from 74 to **80 packages** (26.3%). The modest shift here reflects a real constraint: the packages most affected by 2× are the ones whose current LOW status depends on slow but nonzero adoption velocity. Many packages with rate=0 today continue to show rate=0 — they simply haven't been researched yet.

Under **5× disclosure rate** (plausible within 12–18 months as model capability spreads beyond current Glasswing partners): the HIGH+CRITICAL population grows to **105 packages** (34.5%), a **42% increase** from today. Five packages cross from MEDIUM into CRITICAL — packages like `fibers`, `apidoc`, and `gridfs-stream` that currently have UNKNOWN adoption metadata and moderate historical CVE rates. Under 5× discovery pressure, their advisory rate crosses the 2-per-month threshold with no active maintainer to respond. These are not obscure packages: they appear in the transitive dependency graphs of legacy Node.js applications running in production today, discoverable in any `package-lock.json` with `node patch-gap.js --list`.

The 5× scenario is not an upper bound. XBOW's 98.5% figure on Opus 4.7 was on a benchmark designed for human expert testing. If the next model release does to that benchmark what Opus 4.7 did to Opus 4.6's score, we are inside the 5× window on meaningful research targets.

## What changes

The first-order casualty is CVSS-ranked vulnerability dashboards. CVSS was designed to answer "how severe is this vulnerability if exploited?" It does not answer "how long will this package spend in the disclosed-but-unpatched state?" In the coming regime, the latter question dominates the loss curve, because severity is cheap to find and the gap is where exposure accumulates.

This matters beyond security teams. **Insurance underwriters** writing cyber policies now price on CVSS-weighted exposure; a portfolio of LOW-severity-but-HIGH-velocity-gap dependencies will look clean to current actuarial models while accumulating real risk. **FedRAMP-style attestation programs** require artifact-based evidence of patching; they will need to add a temporal dimension — not just "is there a patched version?" but "how quickly does the ecosystem reach it?" **EU Cyber Resilience Act** compliance tooling is being built today on SBOM static analysis; the compliance teams buying it will discover within two years that a static SBOM answers the wrong question in a world where the binding variable is maintainer queueing capacity.

The signal that replaces CVSS for dependency risk prioritization is a velocity-adjusted one: disclosure rate per upstream weighted by adoption latency of the corresponding fix downstream. No current commercial tool produces this signal. The dataset and methodology in this project are a first sketch of what it would take to compute it at scale.

## Try it yourself

Score your own `package-lock.json` against the dataset in under a minute:

```bash
# Requires Node.js >= 18
node patch-gap.js /path/to/your/package-lock.json
```

Exit code 1 means at least one HIGH or CRITICAL patch-velocity gap package is in your graph. Run `node patch-gap.js --list` to see the full 304-package distribution. Generate the projection chart with `python chart.py` (requires matplotlib, pandas).

---

## References

- (Anthropic, 2026) — "Introducing Claude Opus 4.7." Anthropic Blog, April 2026. https://www.anthropic.com/news/claude-opus-4-7
- (XBOW, 2026) — XBOW Autonomous Penetration Testing Benchmark, Opus 4.6 vs. Opus 4.7 comparative results. https://xbow.com/blog/opus-47-benchmark/
- (Mozilla, 2026) — "Mozilla patches 271 Firefox security vulnerabilities with AI assistance." Via Anthropic (2026) above. https://www.anthropic.com/news/claude-opus-4-7
