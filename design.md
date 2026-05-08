---
created: 2026-05-07T13:07:29Z
updated: 2026-05-07T13:07:29Z
signed_by: [Vishvakarma (Architect)]
type: design
project_id: 2026-W19-patch-velocity-asymmetry
---

# Design: Patch-Velocity Asymmetry

## Overview

This artifact argues — with data — that the binding constraint of the software supply-chain loss curve has migrated. Frontier AI (Claude Opus 4.7 / Mythos) has made high-quality vulnerability discovery mostly model-bottlenecked rather than expert-bottlenecked, while OSS maintainer patch capacity remains human-bound and flat. The result is a structural widening of the "disclosed-but-unpatched" window for the long tail of mid-popularity dependencies that production systems transitively rely on. This is not a tooling gap story; it is a queueing-theory story.

The artifact makes the claim concrete and falsifiable by quantifying today's gap across the top-N npm and PyPI packages using two years of public CVE/OSV/GitHub Security Advisory data, then projecting forward under 2× and 5× disclosure-rate scenarios. The key insight it encodes is that CVSS rank is the wrong signal for 2027: the right per-dependency signal is `disclosure_rate(upstream) − patch_velocity(maintainer)`. A dependency with moderate-severity disclosures arriving faster than its maintainer ships fixes is strictly worse in the coming regime than a high-severity dependency whose maintainer ships same-week.

The deliverable is a four-part artifact: a CLI (`node patch-gap.js`) that scores any `package-lock.json` against the dataset; the dataset itself; a short essay that makes the queueing reformulation; and a single chart showing the gap distribution today and the two forward projections. The CLI is the reproducibility hook — any reader can self-score their own production surface in under five minutes.

## Form

This artifact satisfies two forms from the innovation bar simultaneously:

- **Working artifact** — repo + writeup + reproducible CLI demo (`node patch-gap.js <path/to/package-lock.json>`).
- **Strong-POV essay** — opinionated framing backed by the dataset and chart; not pure opinion.

The working artifact is the primary form because the claim ("disclosed-but-unpatched becomes the dominant exposure class") must be evidenced by a number, not asserted. The essay is the secondary form because the queueing reformulation of the CVSS-vs-velocity tension is the intellectual contribution, and it needs to stand on its own for security blogs to reprint the chart.

## Success criteria

1. `node patch-gap.js ./package-lock.json` runs end-to-end on a stock Node.js ≥18 environment without errors and prints a scored table within 60 seconds.
2. The dataset (`data/sample-dataset.json`) covers at minimum 200 packages across npm and PyPI, each with: package name, ecosystem, monthly disclosure rate, median days-to-fix-released, downstream adoption bucket, gap bucket, CVE count, and notes. No package entry is empty on all five core scored fields.
3. The chart (`chart.py`) runs with `python chart.py` and produces `patch-gap-chart.png` without network access, reading only from `data/sample-dataset.json`.
4. The essay (`analysis.md`) uses the word "queueing" at least once in a non-trivial structural argument, cites specific numbers from the dataset, and contains a forward projection for both 2× and 5× disclosure-rate scenarios.
5. A reviewer following only the README can reproduce the full artifact (dataset scoring, chart, CLI self-score) in under 30 minutes on macOS or Linux without creating any accounts.
6. The Self-Critic can read the dataset and independently verify that at least one entry crosses the "more time disclosed-and-unpatched than secure" threshold under the 5× projection scenario (i.e., appears in the CRITICAL bucket under 5× even if not today).
7. The CLI's exit code is 0 for a clean lockfile (no packages in the dataset with gap-bucket HIGH or CRITICAL), non-zero when at least one HIGH or CRITICAL gap-bucket package appears. This makes it usable in CI.

## Approach

### artifact/README.md

Purpose: public-facing intro; the document any reader hits first; the reproducibility contract made prose.

Key sections:
- One-paragraph framing of the patch-velocity asymmetry problem (mirrors essay intro but shorter).
- Prerequisites: Node.js ≥18, Python ≥3.10, `pip install matplotlib pandas`.
- Three commands the reader runs, in order: (1) `node patch-gap.js ./package-lock.json`, (2) `python chart.py`, (3) `node patch-gap.js --list` to dump the full dataset table. Expected output shown inline as terminal block.
- Data sources section naming CVE/OSV/GitHub Security Advisory as origins; stating explicitly that downstream-adoption data uses a coarse bucket methodology.
- Link to `analysis.md`.
- License: MIT.

### artifact/patch-gap.js

Language: JavaScript (Node.js, CommonJS). No TypeScript — no build step required.

Purpose: CLI entry point; loads the bundled dataset; accepts one argument (path to `package-lock.json`); scores it; prints results; exits with appropriate code.

Key content:
- `#!/usr/bin/env node` shebang.
- Reads `data/sample-dataset.json` relative to `__dirname` (not `process.cwd()`).
- Parses `package-lock.json` at provided path. Handles lockfile v1 (flat `dependencies`) and v2/v3 (`packages` with `node_modules/` prefix). Extracts name and version for each entry.
- For each package name found in lockfile, looks up in dataset. npm-only matching from lockfiles (PyPI packages are in the dataset for chart completeness but not matched from a `package-lock.json`).
- Prints a table: package name | version in lockfile | gap bucket | disclosure rate | median days-to-fix. Packages with no dataset entry print "not in dataset."
- Summary line: "N of M packages scored. X are HIGH or CRITICAL gap."
- Exit code: 1 if any scored package is HIGH or CRITICAL; 0 otherwise.
- `--list` flag: print full dataset as table and exit 0.
- `--json` flag: output results as JSON to stdout.
- Zero external npm dependencies. Node.js built-ins only (`fs`, `path`, `process`).

### artifact/package.json

Purpose: npm package manifest.

Key content:
- `"name": "patch-gap"`
- `"version": "0.1.0"`
- `"bin": { "patch-gap": "./patch-gap.js" }`
- `"main": "./patch-gap.js"`
- `"dependencies": {}`
- `"engines": { "node": ">=18" }`
- `"license": "MIT"`
- `"files": ["patch-gap.js", "data/"]`

Note: The CLI is tested locally via `node patch-gap.js`. The README uses `node patch-gap.js` rather than `npx` to avoid requiring a published package.

### artifact/data/sample-dataset.json

Purpose: the evidential backbone; what the CLI reads; what the chart reads; what the essay cites.

Format: JSON array. Each object has exactly these fields:

```json
{
  "name": "string",
  "ecosystem": "npm | pypi",
  "monthly_disclosure_rate": "number",
  "median_days_to_fix": "number | null",
  "downstream_adoption_bucket": "FAST | MEDIUM | SLOW | UNKNOWN",
  "gap_bucket": "LOW | MEDIUM | HIGH | CRITICAL",
  "cve_count_24mo": "integer",
  "notes": "string"
}
```

Scope: top-200 npm packages by weekly download count + top-100 PyPI packages by monthly download count = 300 total. Builder populates using OSV.dev API (preferred for npm/PyPI tagging), NVD CVE API 2.0, and registry APIs for fix-version dates. The 24-month window: 2024-05-01 through 2026-04-30.

Zero-disclosure packages are included with `monthly_disclosure_rate: 0`, `cve_count_24mo: 0`, `gap_bucket: "LOW"`.

Data collection is not part of the reader reproducibility contract — only scoring and charting are. The README states: "Dataset was collected in May 2026 from NVD, OSV, npm registry, and PyPI. Re-collection will yield different numbers as new CVEs are published."

### artifact/analysis.md

Purpose: the essay; the intellectual contribution; standalone readable without the CLI.

Length: 1200–1800 words.

Structure (exact H2 headings):
1. `## The acceleration asymmetry` — state the claim; cite Mozilla 271-fixes and XBOW 54.5→98.5% jump; establish discovery is model-bottlenecked.
2. `## A queueing problem, not a tooling problem` — introduce `disclosure_rate − patch_velocity` reformulation; explain why CVSS rank is wrong in this regime; use queueing framing explicitly.
3. `## What the data shows` — cite specific numbers from the dataset; name at least three packages from HIGH or CRITICAL bucket; state fraction in each gap bucket today; acknowledge coarse-bucket limitation in one sentence.
4. `## The projection` — describe 2× and 5× scenarios; state what fraction crosses "more time disclosed-and-unpatched than secure" threshold; numbers must be computed from the dataset.
5. `## What changes` — name downstream consumers: insurance underwriters, FedRAMP attestation, EU CRA compliance tooling; state they need a new signal.
6. `## Try it yourself` — point to `node patch-gap.js` and the chart.
7. `## References` — full URLs for Anthropic Opus 4.7 announcement, XBOW benchmark, Mozilla 271-fixes report.

### artifact/chart.py

Purpose: generates the single chart that security-blog audiences can reprint.

Language: Python. Runs with `python chart.py` from within `artifact/`. No CLI arguments.

Output: `patch-gap-chart.png` in current directory. `plt.savefig()` only — no `plt.show()`.

Chart: two-panel figure, 12×5 inches at 150 dpi.

Left panel — "Today's patch-velocity gap (top-300 packages)": horizontal stacked bar showing count per gap bucket. LOW=green, MEDIUM=yellow, HIGH=orange, CRITICAL=red.

Right panel — "Projected gap under 2× and 5× disclosure acceleration": grouped bar chart. X-axis: gap bucket. Y-axis: fraction of packages. Three groups: Today / 2× / 5×. Colors: Today=steelblue, 2×=darkorange, 5×=crimson. Dashed horizontal line at y=0.5 labeled "majority threshold."

Projection: multiply each package's `monthly_disclosure_rate` by 2.0 (or 5.0); recompute `gap_bucket` using the authoritative threshold table below. `median_days_to_fix` and `downstream_adoption_bucket` held constant. Computed in-memory from the single dataset JSON.

Dependencies: `matplotlib`, `pandas`. Builder pins latest stable versions. No other imports beyond `json`, `pathlib`.

## Key design decisions

### Language choice: JavaScript for CLI, Python for chart

`npx patch-gap` ergonomics require npm distribution, which requires JavaScript. No TypeScript — no build step. Zero runtime deps so `npx` fetches and runs without a separate install. Python for chart because `matplotlib` + `pandas` is the lowest-friction chart stack for data-literate readers, and producing a static PNG from Python without a headless browser is trivial.

### Downstream-adoption inference: downgraded to coarse bucket (Filter Critic concern addressed)

The Filter Critic flagged that lockfile-corpus sampling is non-trivial. This design drops it entirely. `downstream_adoption_bucket` (FAST / MEDIUM / SLOW / UNKNOWN) is derived from registry API metadata only:

- **FAST**: patched version appeared on registry within 7 days of CVE publication in >50% of the package's CVEs in the window.
- **MEDIUM**: patched version appeared within 30 days in >50% of CVEs.
- **SLOW**: patched version appeared after 30 days, or appeared but adoption evidence is absent.
- **UNKNOWN**: zero CVEs in window, or no fix version ever released.

No lockfile corpus is sampled. The essay acknowledges this limitation in one sentence.

### Gap bucket thresholds (authoritative — both patch-gap.js and chart.py must use these exactly)

| monthly_disclosure_rate | downstream_adoption_bucket | gap_bucket |
|---|---|---|
| 0 | any | LOW |
| > 0 and ≤ 0.5 | FAST or MEDIUM | LOW |
| > 0 and ≤ 0.5 | SLOW or UNKNOWN | MEDIUM |
| > 0.5 and ≤ 2.0 | FAST | MEDIUM |
| > 0.5 and ≤ 2.0 | MEDIUM | MEDIUM |
| > 0.5 and ≤ 2.0 | SLOW or UNKNOWN | HIGH |
| > 2.0 | FAST | HIGH |
| > 2.0 | MEDIUM or SLOW | HIGH |
| > 2.0 | UNKNOWN | CRITICAL |
| any | SLOW and median_days_to_fix > 90 | CRITICAL (override) |

CRITICAL override: if `median_days_to_fix > 90` AND `downstream_adoption_bucket == SLOW`, gap_bucket = CRITICAL regardless of disclosure rate. Checked last.

These thresholds are design choices, not empirically fitted. The essay must state this in one sentence.

### Package scope: top-200 npm + top-100 PyPI = 300 total

300 entries is the minimum for a meaningful distribution chart. Builder must not reduce below 200 total without noting it as a deviation in draft.md.

### Chart tool: matplotlib only, no interactive output

Static PNG, `plt.savefig()` not `plt.show()`. No Plotly, Altair, or Bokeh.

## Dependencies and constraints

CLI (`patch-gap.js`):
- Runtime: Node.js built-ins only. Zero npm runtime dependencies.

Chart (`chart.py`):
- `matplotlib` — Builder checks and pins latest stable version at build time.
- `pandas` — Builder checks and pins latest stable version at build time.
- Standard library: `json`, `pathlib`.

Dataset collection (Builder tooling, not shipped):
- Any HTTP client for querying NVD CVE API 2.0, OSV.dev API, npm registry, PyPI JSON API.

Constraints:
- CLI: zero runtime npm deps. Non-negotiable.
- `chart.py`: reads only `data/sample-dataset.json`. No network access at chart-generation time.
- `patch-gap.js`: reads only `data/sample-dataset.json` and user-provided lockfile. No network access.
- All files work on macOS 12+ and Ubuntu 22.04+.

## Reproducibility contract

From within `artifact/`:

```bash
# Score your own lockfile (Node.js ≥18)
node patch-gap.js /path/to/your/package-lock.json

# Generate the chart (Python ≥3.10)
pip install matplotlib pandas
python chart.py

# View full dataset
node patch-gap.js --list
```

Command 1: table of matched packages + summary line + exit code 0 or 1. Completes in <5 seconds.
Command 2: `patch-gap-chart.png` written to current directory. No interactive window. Completes in <30 seconds.
Command 3: formatted table of all 300 dataset entries. Completes in <2 seconds.

Total from scratch including pip install: under 3 minutes. Well within the 30-minute innovation-bar limit.

What proves the claim: the chart's right panel shows visible rightward shift under the 5× scenario. The essay's "## The projection" section states the exact fraction crossing the "majority threshold" line, computable by any reader by inspecting `chart.py`'s projection arrays. Scoring a real lockfile containing any named HIGH/CRITICAL package produces exit code 1.
