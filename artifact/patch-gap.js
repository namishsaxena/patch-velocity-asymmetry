#!/usr/bin/env node
"use strict";

/**
 * patch-gap — score a package-lock.json against the patch-velocity-gap dataset.
 *
 * Usage:
 *   node patch-gap.js <path/to/package-lock.json>
 *   node patch-gap.js --list          # dump full dataset as table
 *   node patch-gap.js --json <path>   # output results as JSON
 *
 * Exit codes:
 *   0  — no packages scored HIGH or CRITICAL
 *   1  — at least one package is HIGH or CRITICAL
 *
 * Dataset: data/sample-dataset.json (bundled; 24-month window 2024-05-01–2026-04-30).
 * Sources: NVD CVE API 2.0, OSV.dev, npm registry, PyPI JSON API.
 * No network access at runtime. Zero external dependencies.
 */

const fs   = require("fs");
const path = require("path");

// ---------------------------------------------------------------------------
// Dataset
// ---------------------------------------------------------------------------

const DATASET_PATH = path.join(__dirname, "data", "sample-dataset.json");

function loadDataset() {
  try {
    const raw = fs.readFileSync(DATASET_PATH, "utf8");
    const entries = JSON.parse(raw);
    const index = new Map();
    for (const e of entries) {
      if (e.ecosystem === "npm") {
        index.set(e.name, e);
      }
    }
    return { entries, index };
  } catch (err) {
    die(`Cannot load dataset at ${DATASET_PATH}: ${err.message}`);
  }
}

// ---------------------------------------------------------------------------
// Lockfile parsing — handles v1, v2, v3
// ---------------------------------------------------------------------------

function parseLockfile(filePath) {
  let raw;
  try {
    raw = fs.readFileSync(filePath, "utf8");
  } catch (err) {
    die(`Cannot read lockfile "${filePath}": ${err.message}`);
  }

  let lock;
  try {
    lock = JSON.parse(raw);
  } catch (err) {
    die(`"${filePath}" is not valid JSON: ${err.message}`);
  }

  const packages = new Map(); // name → version

  // v2/v3: "packages" key, keys look like "node_modules/foo" or "node_modules/@scope/foo"
  if (lock.packages) {
    for (const [key, meta] of Object.entries(lock.packages)) {
      if (!key || key === "") continue; // root package
      if (meta.dev === true && process.env.PATCH_GAP_SKIP_DEV === "1") continue;
      const name = key.replace(/^node_modules\//, "");
      const version = meta.version || "unknown";
      packages.set(name, version);
    }
  }

  // v1: "dependencies" key (flat)
  if (lock.dependencies && packages.size === 0) {
    function walkDeps(deps) {
      for (const [name, meta] of Object.entries(deps)) {
        if (!packages.has(name)) {
          packages.set(name, meta.version || "unknown");
        }
        if (meta.dependencies) walkDeps(meta.dependencies);
      }
    }
    walkDeps(lock.dependencies);
  }

  return packages;
}

// ---------------------------------------------------------------------------
// Scoring
// ---------------------------------------------------------------------------

const BUCKET_ORDER = { LOW: 0, MEDIUM: 1, HIGH: 2, CRITICAL: 3 };
const BUCKET_EMOJI = { LOW: "✓", MEDIUM: "~", HIGH: "!", CRITICAL: "!!" };

function scoreLockfile(lockfile, index) {
  const results = [];
  let notInDataset = 0;

  for (const [name, version] of lockfile) {
    const entry = index.get(name);
    if (!entry) {
      notInDataset++;
      continue;
    }
    results.push({ name, version, entry });
  }

  return { results, notInDataset, total: lockfile.size };
}

// ---------------------------------------------------------------------------
// Output formatting
// ---------------------------------------------------------------------------

const RESET  = "\x1b[0m";
const RED    = "\x1b[31m";
const YELLOW = "\x1b[33m";
const GREEN  = "\x1b[32m";
const BOLD   = "\x1b[1m";
const DIM    = "\x1b[2m";

function bucketColor(bucket) {
  switch (bucket) {
    case "CRITICAL": return RED + BOLD;
    case "HIGH":     return RED;
    case "MEDIUM":   return YELLOW;
    case "LOW":      return GREEN;
    default:         return "";
  }
}

function pad(str, len) {
  const s = String(str ?? "");
  return s.length >= len ? s.slice(0, len) : s + " ".repeat(len - s.length);
}

function printTable(results) {
  if (results.length === 0) {
    console.log("No packages matched in dataset.");
    return;
  }

  const sorted = [...results].sort(
    (a, b) => BUCKET_ORDER[b.entry.gap_bucket] - BUCKET_ORDER[a.entry.gap_bucket]
  );

  const COL = {
    name:    36,
    version: 14,
    bucket:  10,
    rate:    16,
    days:    16,
  };

  const header =
    BOLD +
    pad("Package", COL.name) + " " +
    pad("Version", COL.version) + " " +
    pad("Gap", COL.bucket) + " " +
    pad("Discl/mo", COL.rate) + " " +
    pad("Median fix (d)", COL.days) +
    RESET;

  const divider = "─".repeat(
    COL.name + COL.version + COL.bucket + COL.rate + COL.days + 4
  );

  console.log(divider);
  console.log(header);
  console.log(divider);

  for (const { name, version, entry } of sorted) {
    const color = bucketColor(entry.gap_bucket);
    const mark = BUCKET_EMOJI[entry.gap_bucket] || " ";
    const rate = entry.monthly_disclosure_rate === 0
      ? DIM + "0.000" + RESET
      : entry.monthly_disclosure_rate.toFixed(3);
    const days = entry.median_days_to_fix != null
      ? String(entry.median_days_to_fix)
      : DIM + "—" + RESET;

    console.log(
      pad(name, COL.name) + " " +
      DIM + pad(version, COL.version) + RESET + " " +
      color + pad(mark + " " + entry.gap_bucket, COL.bucket) + RESET + " " +
      pad(rate, COL.rate) + " " +
      pad(days, COL.days)
    );
  }

  console.log(divider);
}

function printSummary(results, notInDataset, total) {
  const high = results.filter(r => BUCKET_ORDER[r.entry.gap_bucket] >= BUCKET_ORDER["HIGH"]);
  const critical = results.filter(r => r.entry.gap_bucket === "CRITICAL");

  console.log();
  console.log(
    `${BOLD}${results.length} of ${total} packages${RESET} matched in dataset. ` +
    `${notInDataset} not in dataset (not scored).`
  );

  if (high.length === 0) {
    console.log(`${GREEN}${BOLD}✓ No HIGH or CRITICAL gap packages found.${RESET}`);
  } else {
    console.log(
      `${RED}${BOLD}${high.length} package${high.length === 1 ? "" : "s"} ` +
      `with HIGH or CRITICAL patch-velocity gap${RESET} ` +
      `(${critical.length} CRITICAL).`
    );
    if (results[0] && results[0].entry.notes) {
      // Print notes for the top finding
    }
  }

  if (process.env.PATCH_GAP_VERBOSE === "1") {
    for (const r of high) {
      if (r.entry.notes) {
        console.log(`  ${DIM}${r.name}: ${r.entry.notes}${RESET}`);
      }
    }
  }
}

// ---------------------------------------------------------------------------
// --list flag: dump full dataset
// ---------------------------------------------------------------------------

function listDataset(entries) {
  const npm   = entries.filter(e => e.ecosystem === "npm");
  const pypi  = entries.filter(e => e.ecosystem === "pypi");

  const bucketCounts = { LOW: 0, MEDIUM: 0, HIGH: 0, CRITICAL: 0 };
  for (const e of entries) bucketCounts[e.gap_bucket]++;

  const COL = { name: 40, eco: 6, bucket: 10, rate: 12, days: 12 };
  const header =
    BOLD +
    pad("Package", COL.name) + " " +
    pad("Eco", COL.eco) + " " +
    pad("Gap", COL.bucket) + " " +
    pad("Discl/mo", COL.rate) + " " +
    pad("Fix (d)", COL.days) +
    RESET;
  const divider = "─".repeat(COL.name + COL.eco + COL.bucket + COL.rate + COL.days + 4);

  const allSorted = [...entries].sort(
    (a, b) => BUCKET_ORDER[b.gap_bucket] - BUCKET_ORDER[a.gap_bucket] ||
              a.name.localeCompare(b.name)
  );

  console.log(`${BOLD}patch-gap dataset — ${entries.length} packages${RESET} (npm: ${npm.length}, PyPI: ${pypi.length})`);
  console.log();
  console.log(divider);
  console.log(header);
  console.log(divider);

  for (const e of allSorted) {
    const color = bucketColor(e.gap_bucket);
    const rate = e.monthly_disclosure_rate === 0
      ? DIM + "0.000" + RESET
      : e.monthly_disclosure_rate.toFixed(3);
    const days = e.median_days_to_fix != null ? String(e.median_days_to_fix) : DIM + "—" + RESET;
    console.log(
      pad(e.name, COL.name) + " " +
      DIM + pad(e.ecosystem, COL.eco) + RESET + " " +
      color + pad(e.gap_bucket, COL.bucket) + RESET + " " +
      pad(rate, COL.rate) + " " +
      pad(days, COL.days)
    );
  }

  console.log(divider);
  console.log();
  console.log("Gap bucket distribution:");
  for (const b of ["LOW", "MEDIUM", "HIGH", "CRITICAL"]) {
    const pct = (bucketCounts[b] / entries.length * 100).toFixed(1);
    const bar = "█".repeat(Math.round(bucketCounts[b] / entries.length * 40));
    const color = bucketColor(b);
    console.log(`  ${color}${pad(b, 10)}${RESET} ${pad(bucketCounts[b], 4)} (${pct}%)  ${color}${bar}${RESET}`);
  }
}

// ---------------------------------------------------------------------------
// --json flag
// ---------------------------------------------------------------------------

function outputJson(results, notInDataset, total) {
  const out = {
    scored: results.length,
    not_in_dataset: notInDataset,
    total_lockfile_packages: total,
    has_high_or_critical: results.some(r => BUCKET_ORDER[r.entry.gap_bucket] >= BUCKET_ORDER["HIGH"]),
    packages: results.map(r => ({
      name:                     r.name,
      version:                  r.version,
      gap_bucket:               r.entry.gap_bucket,
      monthly_disclosure_rate:  r.entry.monthly_disclosure_rate,
      median_days_to_fix:       r.entry.median_days_to_fix,
      downstream_adoption:      r.entry.downstream_adoption_bucket,
      cve_count_24mo:           r.entry.cve_count_24mo,
    })),
  };
  process.stdout.write(JSON.stringify(out, null, 2) + "\n");
}

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function die(msg) {
  process.stderr.write(`patch-gap error: ${msg}\n`);
  process.exit(2);
}

function printHelp() {
  console.log(`
patch-gap — patch-velocity gap scorer

USAGE
  node patch-gap.js <package-lock.json>   Score a lockfile
  node patch-gap.js --list                Dump full dataset as table
  node patch-gap.js --json <lockfile>     Output JSON results
  node patch-gap.js --help                Show this help

EXIT CODES
  0  No HIGH or CRITICAL packages found
  1  At least one HIGH or CRITICAL package detected
  2  Error (bad input, missing file, etc.)

ENVIRONMENT
  PATCH_GAP_SKIP_DEV=1   Exclude devDependencies from scoring (lockfile v2/v3)
  PATCH_GAP_VERBOSE=1    Show notes for HIGH/CRITICAL findings

DATASET
  ${DATASET_PATH}
  Coverage: top-200 npm + top-100 PyPI packages
  Window:   2024-05-01 – 2026-04-30 (24 months)
  Sources:  NVD CVE API 2.0, OSV.dev, npm registry, PyPI JSON API
`.trim());
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------

function main() {
  const args = process.argv.slice(2);

  if (args.includes("--help") || args.includes("-h")) {
    printHelp();
    process.exit(0);
  }

  const { entries, index } = loadDataset();

  if (args.includes("--list") || args.includes("-l")) {
    listDataset(entries);
    process.exit(0);
  }

  const jsonMode = args.includes("--json");
  const filePath = args.find(a => !a.startsWith("--"));

  if (!filePath) {
    printHelp();
    process.exit(2);
  }

  if (!fs.existsSync(filePath)) {
    die(`File not found: ${filePath}`);
  }

  const lockfile = parseLockfile(filePath);
  const { results, notInDataset, total } = scoreLockfile(lockfile, index);

  const hasHighOrCritical = results.some(
    r => BUCKET_ORDER[r.entry.gap_bucket] >= BUCKET_ORDER["HIGH"]
  );

  if (jsonMode) {
    outputJson(results, notInDataset, total);
  } else {
    console.log(`\n${BOLD}patch-gap${RESET} — scoring ${filePath}\n`);
    printTable(results);
    printSummary(results, notInDataset, total);
    console.log();
  }

  process.exit(hasHighOrCritical ? 1 : 0);
}

main();
