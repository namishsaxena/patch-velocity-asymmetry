# patch-gap

**Score your production dependencies against the patch-velocity-gap dataset.**

AI-accelerated vulnerability discovery (Claude Opus 4.7 jumped from 54.5% to 98.5% on XBOW's autonomous pen-testing benchmark in a single release) is about to decouple the rate of public CVE disclosure from the rate at which OSS maintainers ship fixes. The binding constraint is shifting from *finding bugs* to *shipping patches at scale*. CVSS ranks severity; it doesn't rank how long a dependency will spend in the disclosed-but-unpatched state. This tool gives you a first-pass estimate of that gap for your own dependency graph.

---

## Prerequisites

- **Node.js ≥ 18** (for the CLI scorer)
- **Python ≥ 3.10 + matplotlib + pandas** (for the chart)

No API keys, no accounts, no network access at runtime.

---

## Quick start

```bash
# 1. Clone / enter the artifact directory
cd artifact/

# 2. Score your own lockfile
node patch-gap.js /path/to/your/package-lock.json

# 3. Generate the projection chart (install deps first)
python3 -m venv .venv && .venv/bin/pip install "matplotlib==3.9.4" "pandas==2.3.3"
.venv/bin/python chart.py
# → writes patch-gap-chart.png in the current directory

# 4. View the full dataset as a table
node patch-gap.js --list
```

### Expected output from step 2 (example)

```
patch-gap — scoring /path/to/package-lock.json

────────────────────────────────────────────────────────────────────
Package                              Version   Gap        Discl/mo
────────────────────────────────────────────────────────────────────
shelljs                              0.8.5     !! CRITICAL  0.125
passport                             0.6.0     !  HIGH      0.583
lodash                               4.17.21   ✓  LOW       0.083
react                                18.2.0    ✓  LOW       0.000
────────────────────────────────────────────────────────────────────

4 of 4 packages matched. 2 packages with HIGH or CRITICAL patch-velocity gap.
```

Exit code **0** = no HIGH or CRITICAL packages. Exit code **1** = at least one found. Suitable for CI.

---

## CLI flags

| Flag | Effect |
|---|---|
| `<path>` | Score the lockfile at `<path>` |
| `--list` | Print all 304 dataset entries as a table |
| `--json <path>` | Output scoring results as JSON (pipe-friendly) |
| `--help` | Show usage |

### Environment variables

| Var | Effect |
|---|---|
| `PATCH_GAP_SKIP_DEV=1` | Exclude `devDependencies` from scoring (lockfile v2/v3) |
| `PATCH_GAP_VERBOSE=1` | Print notes for HIGH/CRITICAL findings |

---

## Gap bucket definitions

A package's `gap_bucket` is computed from two dimensions: `monthly_disclosure_rate` (average CVE/OSV advisories per month over the 24-month window) and `downstream_adoption_bucket` (how quickly the ecosystem adopts patched versions, derived from registry fix-version publish timing).

| Rate | Adoption | Gap bucket |
|---|---|---|
| 0 | any | LOW |
| > 0 and ≤ 0.5 | FAST or MEDIUM | LOW |
| > 0 and ≤ 0.5 | SLOW or UNKNOWN | MEDIUM |
| > 0.5 and ≤ 2.0 | FAST or MEDIUM | MEDIUM |
| > 0.5 and ≤ 2.0 | SLOW or UNKNOWN | HIGH |
| > 2.0 | FAST / MEDIUM / SLOW | HIGH |
| > 2.0 | UNKNOWN | CRITICAL |
| **any** | SLOW + fix > 90 days | **CRITICAL** (override) |

The CRITICAL override captures the triple-failure case: slow maintainer, slow downstream adoption, and a long fix lag when fixes do arrive. **30 packages (9.9%) are already CRITICAL today** under this definition.

---

## Dataset

- **File:** `data/sample-dataset.json`  
- **Scope:** top-200 npm packages by weekly download count + top-100 PyPI packages by monthly download count (304 entries total)  
- **Window:** 2024-05-01 through 2026-04-30  
- **Sources:** NVD CVE API 2.0, OSV.dev REST API, npm registry API, PyPI JSON API  
- **Adoption bucket:** coarse categorization based on registry metadata (time between CVE publish and fix version appearing on registry). Not derived from lockfile corpus sampling — this is a known limitation. The bucket is auditable from public APIs in ~10 minutes per package.

**Re-collection note:** running the generator against live APIs will produce different numbers as new CVEs are published. The bundled dataset is a snapshot from May 2026.

**PyPI packages and lockfile scoring:** PyPI packages appear in the dataset and in `--list` output, but the lockfile scorer (`node patch-gap.js <lockfile>`) only matches npm packages from a `package-lock.json`. PyPI entries are included for chart completeness and to score the full top-304 dependency universe. A `requirements.txt` scorer is a natural extension not included in this version.

---

## Chart

`python chart.py` produces `patch-gap-chart.png`:

- **Left panel:** today's gap distribution across 304 packages (stacked bar, count per bucket)
- **Right panel:** forward projection under 2× and 5× disclosure-rate acceleration (fraction per bucket, grouped bar). Holds fix-time and adoption behavior constant; models only the discovery-rate increase.

The projection multiplies each package's `monthly_disclosure_rate` by the scenario factor and recomputes the bucket using the same thresholds above. No network access. Reads only `data/sample-dataset.json`.

---

## Essay

`analysis.md` — 1,500-word essay making the full queueing-theory argument, citing specific packages and dataset numbers.

---

## Reproducibility

Total time from fresh clone to verified output: **< 5 minutes** (excluding `pip install` download time).

| Step | Command | Expected time |
|---|---|---|
| Score a lockfile | `node patch-gap.js <path>` | < 5 seconds |
| Generate chart | `.venv/bin/python chart.py` | < 30 seconds |
| Dump dataset | `node patch-gap.js --list` | < 2 seconds |

---

## License

MIT
