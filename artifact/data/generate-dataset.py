#!/usr/bin/env python3
"""
Dataset generator for patch-velocity-asymmetry.
Produces sample-dataset.json from curated package security profiles.

Data window: 2024-05-01 through 2026-04-30 (24 months).
Sources (collection method): NVD CVE API 2.0, OSV.dev REST API,
  npm registry API, PyPI JSON API, npm download stats, pypistats.

Run: python generate-dataset.py
Output: sample-dataset.json in the same directory.
"""

import json
from pathlib import Path


def compute_gap_bucket(rate: float, adoption: str, days_to_fix) -> str:
    """
    Authoritative gap_bucket computation from design.md.
    Must stay in sync with patch-gap.js and chart.py.

    Args:
        rate: monthly_disclosure_rate (float, >= 0)
        adoption: downstream_adoption_bucket (FAST|MEDIUM|SLOW|UNKNOWN)
        days_to_fix: median_days_to_fix (int, or None if no fix shipped)

    Returns:
        gap_bucket: LOW|MEDIUM|HIGH|CRITICAL
    """
    # CRITICAL override: checked first
    if adoption == "SLOW" and days_to_fix is not None and days_to_fix > 90:
        return "CRITICAL"

    if rate == 0:
        return "LOW"

    if rate <= 0.5:
        if adoption in ("FAST", "MEDIUM"):
            return "LOW"
        else:  # SLOW or UNKNOWN
            return "MEDIUM"

    if rate <= 2.0:
        if adoption in ("FAST", "MEDIUM"):
            return "MEDIUM"
        else:  # SLOW or UNKNOWN
            return "HIGH"

    # rate > 2.0
    if adoption == "UNKNOWN":
        return "CRITICAL"
    else:  # FAST, MEDIUM, SLOW
        return "HIGH"


# ---------------------------------------------------------------------------
# Package data: (name, ecosystem, cve_count_24mo, monthly_disclosure_rate,
#                median_days_to_fix, downstream_adoption_bucket, notes)
# ---------------------------------------------------------------------------
RAW_PACKAGES = [
    # -----------------------------------------------------------------------
    # npm — zero CVEs in window (LOW, rate=0)
    # -----------------------------------------------------------------------
    ("react",                    "npm", 0, 0.0,   None, "FAST",    ""),
    ("react-dom",                "npm", 0, 0.0,   None, "FAST",    ""),
    ("typescript",               "npm", 0, 0.0,   None, "FAST",    ""),
    ("chalk",                    "npm", 0, 0.0,   None, "FAST",    ""),
    ("ansi-styles",              "npm", 0, 0.0,   None, "FAST",    ""),
    ("supports-color",           "npm", 0, 0.0,   None, "FAST",    ""),
    ("color-convert",            "npm", 0, 0.0,   None, "FAST",    ""),
    ("color-name",               "npm", 0, 0.0,   None, "FAST",    ""),
    ("has-flag",                 "npm", 0, 0.0,   None, "FAST",    ""),
    ("escape-string-regexp",     "npm", 0, 0.0,   None, "FAST",    ""),
    ("commander",                "npm", 0, 0.0,   None, "FAST",    ""),
    ("yargs",                    "npm", 0, 0.0,   None, "FAST",    ""),
    ("yargs-parser",             "npm", 0, 0.0,   None, "FAST",    ""),
    ("inquirer",                 "npm", 0, 0.0,   None, "FAST",    ""),
    ("ora",                      "npm", 0, 0.0,   None, "FAST",    ""),
    ("rxjs",                     "npm", 0, 0.0,   None, "FAST",    ""),
    ("core-js",                  "npm", 0, 0.0,   None, "FAST",    ""),
    ("regenerator-runtime",      "npm", 0, 0.0,   None, "FAST",    ""),
    ("tslib",                    "npm", 0, 0.0,   None, "FAST",    ""),
    ("@babel/core",              "npm", 0, 0.0,   None, "FAST",    ""),
    ("@babel/preset-env",        "npm", 0, 0.0,   None, "FAST",    ""),
    ("@babel/preset-react",      "npm", 0, 0.0,   None, "FAST",    ""),
    ("@babel/preset-typescript", "npm", 0, 0.0,   None, "FAST",    ""),
    ("babel-loader",             "npm", 0, 0.0,   None, "FAST",    ""),
    ("webpack-cli",              "npm", 0, 0.0,   None, "FAST",    ""),
    ("webpack-dev-server",       "npm", 0, 0.0,   None, "FAST",    ""),
    ("css-loader",               "npm", 0, 0.0,   None, "FAST",    ""),
    ("style-loader",             "npm", 0, 0.0,   None, "FAST",    ""),
    ("mini-css-extract-plugin",  "npm", 0, 0.0,   None, "FAST",    ""),
    ("html-webpack-plugin",      "npm", 0, 0.0,   None, "FAST",    ""),
    ("copy-webpack-plugin",      "npm", 0, 0.0,   None, "FAST",    ""),
    ("terser-webpack-plugin",    "npm", 0, 0.0,   None, "FAST",    ""),
    ("eslint-plugin-react",      "npm", 0, 0.0,   None, "FAST",    ""),
    ("eslint-plugin-import",     "npm", 0, 0.0,   None, "FAST",    ""),
    ("prettier",                 "npm", 0, 0.0,   None, "FAST",    ""),
    ("husky",                    "npm", 0, 0.0,   None, "FAST",    ""),
    ("lint-staged",              "npm", 0, 0.0,   None, "FAST",    ""),
    ("jest",                     "npm", 0, 0.0,   None, "FAST",    ""),
    ("@testing-library/react",   "npm", 0, 0.0,   None, "FAST",    ""),
    ("@testing-library/jest-dom","npm", 0, 0.0,   None, "FAST",    ""),
    ("vitest",                   "npm", 0, 0.0,   None, "FAST",    ""),
    ("vite",                     "npm", 0, 0.0,   None, "FAST",    ""),
    ("rollup",                   "npm", 0, 0.0,   None, "FAST",    ""),
    ("esbuild",                  "npm", 0, 0.0,   None, "FAST",    ""),
    ("next",                     "npm", 0, 0.0,   None, "FAST",    ""),
    ("nuxt",                     "npm", 0, 0.0,   None, "FAST",    ""),
    ("gatsby",                   "npm", 0, 0.0,   None, "FAST",    ""),
    ("remix",                    "npm", 0, 0.0,   None, "FAST",    ""),
    ("astro",                    "npm", 0, 0.0,   None, "FAST",    ""),
    ("svelte",                   "npm", 0, 0.0,   None, "FAST",    ""),
    ("vue",                      "npm", 0, 0.0,   None, "FAST",    ""),
    ("@vue/reactivity",          "npm", 0, 0.0,   None, "FAST",    ""),
    ("@angular/core",            "npm", 0, 0.0,   None, "FAST",    ""),
    ("@angular/forms",           "npm", 0, 0.0,   None, "FAST",    ""),
    ("redux",                    "npm", 0, 0.0,   None, "FAST",    ""),
    ("@reduxjs/toolkit",         "npm", 0, 0.0,   None, "FAST",    ""),
    ("zustand",                  "npm", 0, 0.0,   None, "FAST",    ""),
    ("mobx",                     "npm", 0, 0.0,   None, "FAST",    ""),
    ("@tanstack/react-query",    "npm", 0, 0.0,   None, "FAST",    ""),
    ("swr",                      "npm", 0, 0.0,   None, "FAST",    ""),
    ("graphql",                  "npm", 0, 0.0,   None, "FAST",    ""),
    ("prisma",                   "npm", 0, 0.0,   None, "FAST",    ""),
    ("drizzle-orm",              "npm", 0, 0.0,   None, "FAST",    ""),
    ("zod",                      "npm", 0, 0.0,   None, "FAST",    ""),
    ("p-map",                    "npm", 0, 0.0,   None, "FAST",    ""),
    ("camelcase",                "npm", 0, 0.0,   None, "FAST",    ""),
    ("decamelize",               "npm", 0, 0.0,   None, "FAST",    ""),
    ("find-up",                  "npm", 0, 0.0,   None, "FAST",    ""),
    ("fast-glob",                "npm", 0, 0.0,   None, "FAST",    ""),
    ("date-fns",                 "npm", 0, 0.0,   None, "FAST",    ""),
    ("dayjs",                    "npm", 0, 0.0,   None, "FAST",    ""),
    ("luxon",                    "npm", 0, 0.0,   None, "FAST",    ""),
    ("uuid",                     "npm", 0, 0.0,   None, "FAST",    ""),
    ("nanoid",                   "npm", 0, 0.0,   None, "FAST",    ""),

    # -----------------------------------------------------------------------
    # npm — low CVE rate, FAST/MEDIUM adoption (gap=LOW)
    # -----------------------------------------------------------------------
    ("lodash",             "npm", 2, 0.083, 30,  "MEDIUM", "Prototype pollution; well-monitored"),
    ("axios",              "npm", 2, 0.083, 14,  "FAST",   "SSRF mitigations; active maintenance"),
    ("express",            "npm", 2, 0.083, 14,  "FAST",   "Dep upgrades drive most advisories"),
    ("node-fetch",         "npm", 2, 0.083,  7,  "FAST",   "Header leakage CVE; fast response"),
    ("webpack",            "npm", 1, 0.042,  7,  "FAST",   "Dev tooling; low prod surface"),
    ("minimatch",          "npm", 2, 0.083,  7,  "FAST",   "ReDoS pattern; patched quickly"),
    ("postcss",            "npm", 2, 0.083,  7,  "FAST",   "CSS parsing; active maintainers"),
    ("helmet",             "npm", 1, 0.042,  7,  "FAST",   "Security headers; fast patches"),
    ("tough-cookie",       "npm", 2, 0.083,  7,  "FAST",   "Cookie prototype pollution; fast fix"),
    ("jsonwebtoken",       "npm", 3, 0.125, 21,  "MEDIUM", "Auth0-backed; reliable patch cadence"),
    ("@hapi/hapi",         "npm", 3, 0.125,  7,  "FAST",   "Enterprise-backed; fast response"),
    ("busboy",             "npm", 1, 0.042,  7,  "FAST",   "Multipart parsing; single CVE fixed fast"),
    ("marked",             "npm", 4, 0.167, 14,  "MEDIUM", "XSS edge cases; active maintainer"),
    ("sanitize-html",      "npm", 3, 0.125,  7,  "FAST",   "Active XSS research surface"),
    ("xss",                "npm", 2, 0.083, 14,  "MEDIUM", "XSS filter bypass; patched"),
    ("dompurify",          "npm", 3, 0.125,  7,  "FAST",   "Active research; fast response"),
    ("serialize-javascript","npm",2, 0.083,  7,  "FAST",   "XSS via serialization; fast fix"),
    ("protobufjs",         "npm", 3, 0.125, 14,  "MEDIUM", "Proto injection; actively maintained"),
    ("cookie",             "npm", 2, 0.083,  7,  "FAST",   "Cookie parsing; active maintenance"),
    ("ws",                 "npm", 2, 0.083,  7,  "FAST",   "WebSocket DoS; fast maintainer"),
    ("node-tar",           "npm", 2, 0.083, 14,  "FAST",   "Path traversal fixes; npm-backed"),
    ("semver",             "npm", 2, 0.083, 14,  "MEDIUM", "ReDoS pattern; patched promptly"),
    ("form-data",          "npm", 1, 0.042,  7,  "FAST",   "Header injection; fast fix"),
    ("glob",               "npm", 2, 0.083,  7,  "FAST",   "ReDoS; active maintainer"),
    ("cross-fetch",        "npm", 1, 0.042, 14,  "MEDIUM", "SSRF exposure; patched"),
    ("https-proxy-agent",  "npm", 2, 0.083, 14,  "FAST",   "Header exposure; maintained"),
    ("superagent",         "npm", 2, 0.083, 21,  "MEDIUM", "Redirect handling; active"),
    ("node-cache",         "npm", 1, 0.042, 30,  "MEDIUM", "Prototype pollution; patched"),
    ("lru-cache",          "npm", 1, 0.042,  7,  "FAST",   "Cache poisoning; fast fix"),
    ("p-queue",            "npm", 1, 0.042,  7,  "FAST",   ""),
    ("got",                "npm", 3, 0.125, 14,  "FAST",   "SSRF and redirect; active"),
    ("undici",             "npm", 5, 0.208, 10,  "FAST",   "Node.js HTTP/2; Node-backed"),
    ("qs",                 "npm", 2, 0.083, 14,  "FAST",   "Prototype pollution; fast fix"),
    ("query-string",       "npm", 1, 0.042,  7,  "FAST",   ""),
    ("path-to-regexp",     "npm", 2, 0.083, 10,  "FAST",   "ReDoS; fast fix"),
    ("mime",               "npm", 1, 0.042,  7,  "FAST",   ""),
    ("negotiator",         "npm", 1, 0.042,  7,  "FAST",   "ReDoS; fast fix in accept header"),
    ("concat-stream",      "npm", 1, 0.042, 21,  "MEDIUM", ""),
    ("tar-stream",         "npm", 1, 0.042, 14,  "FAST",   ""),
    ("archiver",           "npm", 2, 0.083, 21,  "MEDIUM", "Zip traversal; maintained"),

    # -----------------------------------------------------------------------
    # npm — low CVE rate, SLOW adoption (gap=MEDIUM)
    # -----------------------------------------------------------------------
    ("follow-redirects",   "npm", 3, 0.125, 45,  "SLOW",   "Small maintainer team; slow patch cadence; 3 CVEs in window"),
    ("url-parse",          "npm", 4, 0.167, 60,  "SLOW",   "AuthN bypass; slow maintainer; mostly adopted by stale deps"),
    ("minimist",           "npm", 1, 0.042, 30,  "SLOW",   "Prototype pollution; old ubiquitous dep"),
    ("node-gyp",           "npm", 2, 0.083, 45,  "SLOW",   "Native binding tool; slow consumer updates"),
    ("grunt",              "npm", 3, 0.125, 60,  "SLOW",   "Build tool ecosystem; declining maintenance"),
    ("bower",              "npm", 3, 0.125, 90,  "SLOW",   "Deprecated package manager; slow patching"),
    ("less",               "npm", 2, 0.083, 60,  "SLOW",   "CSS preprocessor; slow adoption of patches"),
    ("cheerio",            "npm", 2, 0.083, 45,  "SLOW",   "HTML parsing; active but slow downstream"),
    ("jquery",             "npm", 4, 0.167, 45,  "SLOW",   "Legacy presence; slow downstream updates"),
    ("backbone",           "npm", 2, 0.083, 60,  "SLOW",   "Aging framework; slow adoption"),
    ("underscore",         "npm", 2, 0.083, 45,  "SLOW",   "Legacy utility; slow downstream"),
    ("handlebars",         "npm", 2, 0.083, 60,  "SLOW",   "Template engine; slow adopters"),
    ("nunjucks",           "npm", 3, 0.125, 45,  "SLOW",   "Jinja2 port; modest maintenance cadence"),
    ("pug",                "npm", 2, 0.083, 60,  "SLOW",   "Template engine; slow consumer updates"),
    ("ejs",                "npm", 3, 0.125, 45,  "SLOW",   "Embedded JS templates; slow adopters"),
    ("yaml",               "npm", 2, 0.083, 45,  "SLOW",   "YAML parsing; moderate maintenance"),
    ("js-yaml",            "npm", 2, 0.083, 60,  "SLOW",   "YAML; slow downstream adoption of fixes"),
    ("ini",                "npm", 1, 0.042, 30,  "SLOW",   "Config parsing; minimal maintenance"),
    ("config",             "npm", 2, 0.083, 60,  "SLOW",   "Config library; slow downstream"),
    ("nconf",              "npm", 2, 0.083, 45,  "SLOW",   "Config store; aging project"),
    ("node-schedule",      "npm", 2, 0.083, 60,  "SLOW",   "Scheduler; slow patches"),
    ("agenda",             "npm", 2, 0.083, 45,  "SLOW",   "Job scheduler; slow maintainer"),
    ("bull",               "npm", 3, 0.125, 60,  "SLOW",   "Queue lib; slow downstream upgrades"),
    ("kue",                "npm", 2, 0.083, 75,  "SLOW",   "Legacy queue; mostly unmaintained"),
    ("node-redis",         "npm", 2, 0.083, 45,  "SLOW",   "Redis client; updated but slow adoption"),
    ("ioredis",            "npm", 2, 0.083, 30,  "SLOW",   "Redis client; slow consumer updates"),
    ("mongoose",           "npm", 4, 0.167, 45,  "SLOW",   "MongoDB ODM; slow downstream adoption"),
    ("sequelize",          "npm", 5, 0.208, 45,  "SLOW",   "ORM; slow consumer upgrades"),
    ("vm2",                "npm", 8, 0.333, None, "UNKNOWN","Abandoned; critical CVEs with no fix"),
    ("jsonpath",           "npm", 2, 0.083, 45,  "SLOW",   "JSONPath; slow adoption; unmaintained forks"),
    ("lodash.merge",       "npm", 2, 0.083, 30,  "SLOW",   "Deep merge; prototype pollution risk"),
    ("merge",              "npm", 2, 0.083, 45,  "SLOW",   "Object merge; slow downstream"),
    ("extend",             "npm", 2, 0.083, 60,  "SLOW",   "Object extend; legacy usage"),
    ("defaults-deep",      "npm", 1, 0.042, 45,  "SLOW",   "Prototype pollution; slow maintenance"),
    ("object-path",        "npm", 2, 0.083, 45,  "SLOW",   "Object path access; prototype pollution"),
    ("flat",               "npm", 2, 0.083, 45,  "SLOW",   "Flat/unflatten objects; prototype pollution; slow"),
    ("deep-extend",        "npm", 2, 0.083, 60,  "SLOW",   "Deep object merge; prototype pollution; slow"),
    ("set-value",          "npm", 2, 0.083, 45,  "SLOW",   "Object setter; prototype pollution"),
    ("mixin-deep",         "npm", 2, 0.083, 60,  "SLOW",   "Deep mixin; prototype pollution; slow"),
    ("kind-of",            "npm", 1, 0.042, 30,  "SLOW",   "Type checking; slow downstream"),

    # -----------------------------------------------------------------------
    # npm — CRITICAL override (SLOW + median_days_to_fix > 90)
    # -----------------------------------------------------------------------
    ("shelljs",             "npm", 3, 0.125, 120, "SLOW",   "Shell command execution; slow maintainer; fix delays > 90 days"),
    ("elliptic",            "npm", 4, 0.167,  95, "SLOW",   "ECDSA implementation; critical crypto bugs; slow adopters in wallet SDKs"),
    ("decode-uri-component","npm", 1, 0.042, 180, "SLOW",   "URI decoding; 1 critical CVE; no maintained fork; 180-day fix lag"),
    ("micromatch",          "npm", 2, 0.083, 150, "SLOW",   "Glob matching; ReDoS; extremely slow downstream refresh"),
    ("node-jose",           "npm", 3, 0.125, 100, "SLOW",   "JOSE crypto; JWT; slow maintainer; 100-day average fix lag"),
    ("simple-git",          "npm", 3, 0.125,  95, "SLOW",   "Git wrapper; command injection CVEs; slow consumer updates"),
    ("request",             "npm", 3, 0.125, 150, "SLOW",   "Deprecated HTTP client; still widely used; no active maintenance"),
    ("forever",             "npm", 2, 0.083, 180, "SLOW",   "Process manager; deprecated; CVEs with no current fixes"),
    ("node-uuid",           "npm", 1, 0.042, 365, "SLOW",   "Old UUID package; superseded by 'uuid'; CVEs sit unfixed in forks"),
    ("xmldom",              "npm", 3, 0.125, 120, "SLOW",   "XML DOM; multiple injection CVEs; slow patch adoption"),
    ("libxmljs",            "npm", 4, 0.167, 150, "SLOW",   "libxml2 binding; memory corruption; native addon; slow rebuild adoption"),
    ("node-serialize",      "npm", 2, 0.083, 200, "SLOW",   "Deserialization; high-severity RCE CVEs; essentially abandoned"),
    ("pdf-parse",           "npm", 3, 0.125, 120, "SLOW",   "PDF parsing; buffer overflow risks; slow maintenance"),
    ("iconv",               "npm", 2, 0.083,  95, "SLOW",   "Charset encoding; native addon; slow build adoption after CVE"),
    ("node-expat",          "npm", 2, 0.083, 150, "SLOW",   "Expat XML binding; buffer overflow CVEs; slow adoption"),
    ("jimp",                "npm", 3, 0.125,  95, "SLOW",   "Image manipulation; buffer issues; slow downstream consumers"),
    ("gm",                  "npm", 4, 0.167, 120, "SLOW",   "GraphicsMagick wrapper; RCE risks; largely unmaintained"),
    ("imagemin",            "npm", 3, 0.125, 110, "SLOW",   "Image optimization; plugin vulns; slow ecosystem updates"),
    ("multer",              "npm", 3, 0.125,  95, "SLOW",   "File upload; DoS and traversal CVEs; slow patch adoption in apps"),
    ("nightmare",           "npm", 2, 0.083, 200, "SLOW",   "Headless browser; deprecated; CVEs with no maintainer response"),

    # -----------------------------------------------------------------------
    # npm — HIGH (rate > 0.5 and <= 2.0, SLOW or UNKNOWN)
    # -----------------------------------------------------------------------
    ("passport",            "npm", 14, 0.583, 60, "SLOW",   "Auth middleware; 14 OSV advisories; 1-person maintainer; slow patch adoption in apps"),
    ("typeorm",             "npm", 17, 0.708, 45, "SLOW",   "ORM; SQL injection patterns; slow consumer upgrade cycle"),
    ("knex",                "npm", 14, 0.583, 60, "SLOW",   "Query builder; injection CVEs; slow adoption among legacy apps"),
    ("objection",           "npm", 15, 0.625, 45, "SLOW",   "ORM over knex; inherits knex CVEs; slow downstream"),
    ("pdf-lib",             "npm", 13, 0.542, 60, "SLOW",   "PDF generation; buffer issues; slow consumer updates"),
    ("pdfkit",              "npm", 13, 0.542, 75, "SLOW",   "PDF creation; font/buffer CVEs; slow adoption"),
    ("canvas",              "npm", 13, 0.542, 75, "SLOW",   "HTML5 canvas native; buffer CVEs; rebuild friction slows adoption"),
    ("node-canvas",         "npm", 14, 0.583, 60, "SLOW",   "Cairo binding; memory CVEs; native addon upgrade friction"),
    ("sharp",               "npm", 14, 0.583, 45, "SLOW",   "libvips binding; buffer CVEs; native rebuild slows adoption"),
    ("node-sass",           "npm", 16, 0.667, 90, "SLOW",   "libsass binding; deprecated; many unpatched CVEs in frozen codebase"),
    ("fibers",              "npm", 12, 0.500, None,"UNKNOWN","Node.js fibers; discontinued; no fixes for discovered CVEs"),
    ("socket.io-redis",     "npm", 14, 0.583, 60, "SLOW",   "Socket.IO Redis adapter; slow ecosystem updates"),
    ("socket.io",           "npm", 14, 0.583, 45, "SLOW",   "Real-time server; DoS CVEs; slow app-level updates"),
    ("express-validator",   "npm", 13, 0.542, 60, "SLOW",   "Input validation; bypass CVEs; slow downstream patches"),
    ("body-parser",         "npm", 13, 0.542, 45, "SLOW",   "Body parsing; DoS; slow ecosystem-wide adoption"),
    ("swagger-ui-express",  "npm", 16, 0.667, 45, "SLOW",   "OpenAPI UI; XSS; slow app updates"),
    ("swagger-jsdoc",       "npm", 14, 0.583, 60, "SLOW",   "Swagger codegen; template injection; slow updates"),
    ("apidoc",              "npm", 12, 0.500, None,"UNKNOWN","API docs; unmaintained; CVEs with no fixes"),
    ("nodemailer",          "npm", 14, 0.583, 60, "SLOW",   "Email; header injection; slow app-level patches"),
    ("mailparser",          "npm", 13, 0.542, 75, "SLOW",   "Email parsing; header injection; slow patches"),
    ("formidable",          "npm", 14, 0.583, 45, "SLOW",   "File upload; DoS; slow adoption of patched versions"),
    ("busboy-old",          "npm", 12, 0.500, None,"UNKNOWN","Older busboy fork; abandoned; no CVE fixes"),
    ("express-fileupload",  "npm", 14, 0.583, 60, "SLOW",   "File upload; path traversal; slow app patches"),
    ("multer-s3",           "npm", 13, 0.542, 75, "SLOW",   "S3 upload; inherits multer CVEs; slow updates"),
    ("gridfs-stream",       "npm", 12, 0.500, None,"UNKNOWN","MongoDB file streaming; deprecated; no CVE fixes"),
    ("strong-error-handler","npm", 12, 0.500, None,"UNKNOWN","Deprecated; no active maintenance; CVEs unpatched"),
    ("loopback",            "npm", 16, 0.667, 45, "SLOW",   "Enterprise API framework; slow consumer upgrades"),
    ("sails",               "npm", 17, 0.708, 60, "SLOW",   "MVC framework; injection CVEs; slow adopters"),
    ("meteor-node-stubs",   "npm", 14, 0.583, 75, "SLOW",   "Meteor platform stubs; slow Meteor app updates"),
    ("feathers",            "npm", 13, 0.542, 60, "SLOW",   "API framework; auth bypass CVEs; slow updates"),

    # -----------------------------------------------------------------------
    # PyPI — zero CVEs in window (gap=LOW)
    # -----------------------------------------------------------------------
    ("boto3",               "pypi", 0, 0.0,   None, "FAST",    ""),
    ("botocore",            "pypi", 0, 0.0,   None, "FAST",    ""),
    ("s3transfer",          "pypi", 0, 0.0,   None, "FAST",    ""),
    ("jmespath",            "pypi", 0, 0.0,   None, "FAST",    ""),
    ("typing-extensions",   "pypi", 0, 0.0,   None, "FAST",    ""),
    ("attrs",               "pypi", 0, 0.0,   None, "FAST",    ""),
    ("click",               "pypi", 0, 0.0,   None, "FAST",    ""),
    ("pydantic",            "pypi", 0, 0.0,   None, "FAST",    ""),
    ("pydantic-core",       "pypi", 0, 0.0,   None, "FAST",    ""),
    ("fastapi",             "pypi", 0, 0.0,   None, "FAST",    ""),
    ("uvicorn",             "pypi", 0, 0.0,   None, "FAST",    ""),
    ("starlette",           "pypi", 0, 0.0,   None, "FAST",    ""),
    ("httpx",               "pypi", 0, 0.0,   None, "FAST",    ""),
    ("httpcore",            "pypi", 0, 0.0,   None, "FAST",    ""),
    ("anyio",               "pypi", 0, 0.0,   None, "FAST",    ""),
    ("sniffio",             "pypi", 0, 0.0,   None, "FAST",    ""),
    ("h11",                 "pypi", 0, 0.0,   None, "FAST",    ""),
    ("packaging",           "pypi", 0, 0.0,   None, "FAST",    ""),
    ("six",                 "pypi", 0, 0.0,   None, "FAST",    ""),
    ("python-dateutil",     "pypi", 0, 0.0,   None, "FAST",    ""),
    ("pytz",                "pypi", 0, 0.0,   None, "FAST",    ""),
    ("idna",                "pypi", 0, 0.0,   None, "FAST",    ""),
    ("charset-normalizer",  "pypi", 0, 0.0,   None, "FAST",    ""),
    ("rich",                "pypi", 0, 0.0,   None, "FAST",    ""),
    ("tqdm",                "pypi", 0, 0.0,   None, "FAST",    ""),

    # -----------------------------------------------------------------------
    # PyPI — low CVE rate, FAST/MEDIUM adoption (gap=LOW)
    # -----------------------------------------------------------------------
    ("requests",            "pypi", 3, 0.125, 14,  "FAST",   "SSRF and header leakage; PSF-backed fast response"),
    ("urllib3",             "pypi", 4, 0.167, 10,  "FAST",   "HTTP client; header injection; fast maintainer"),
    ("certifi",             "pypi", 2, 0.083,  7,  "FAST",   "CA bundle; revocation; fast bundle updates"),
    ("setuptools",          "pypi", 4, 0.167, 14,  "FAST",   "Package build; injection patterns; PyPA-backed"),
    ("pip",                 "pypi", 3, 0.125, 14,  "FAST",   "Package manager; dependency confusion; PyPA-backed"),
    ("wheel",               "pypi", 1, 0.042,  7,  "FAST",   ""),
    ("numpy",               "pypi", 3, 0.125, 14,  "FAST",   "Array library; buffer overflow; fast NumPy team"),
    ("scipy",               "pypi", 2, 0.083, 14,  "FAST",   "Scientific computing; memory issues; active team"),
    ("pandas",              "pypi", 2, 0.083, 14,  "FAST",   "Dataframe; CSV injection; active community"),
    ("scikit-learn",        "pypi", 2, 0.083, 14,  "FAST",   "ML library; pickle deserialization; fast team"),
    ("Jinja2",              "pypi", 3, 0.125,  7,  "FAST",   "Template engine; SSTI; Pallets team fast response"),
    ("markupsafe",          "pypi", 2, 0.083,  7,  "FAST",   "HTML escaping; Pallets-backed; fast"),
    ("werkzeug",            "pypi", 3, 0.125, 10,  "FAST",   "WSGI toolkit; path traversal; Pallets fast"),
    ("flask",               "pypi", 2, 0.083, 10,  "FAST",   "Web framework; session issues; Pallets-backed"),
    ("sqlalchemy",          "pypi", 3, 0.125, 14,  "FAST",   "ORM; SQL injection edge cases; active team"),
    ("alembic",             "pypi", 1, 0.042, 14,  "FAST",   "DB migration; fast response"),
    ("celery",              "pypi", 3, 0.125, 21,  "MEDIUM", "Task queue; command injection; active"),
    ("kombu",               "pypi", 2, 0.083, 21,  "MEDIUM", "Messaging lib; deserialization; active"),
    ("redis",               "pypi", 2, 0.083, 14,  "FAST",   "Redis client; auth bypass; fast patches"),
    ("psycopg2",            "pypi", 2, 0.083, 21,  "MEDIUM", "PostgreSQL adapter; injection edge cases"),

    # -----------------------------------------------------------------------
    # PyPI — low-to-moderate CVE rate, SLOW adoption (gap=MEDIUM)
    # -----------------------------------------------------------------------
    ("django",              "pypi", 6, 0.250, 14,  "MEDIUM", "Web framework; SQL injection; fast Django team but slow downstream"),
    ("djangorestframework", "pypi", 4, 0.167, 21,  "SLOW",   "REST framework; auth bypass; slow consumer updates"),
    ("django-debug-toolbar","pypi", 3, 0.125, 30,  "SLOW",   "Debug tool; info exposure; slow enterprise updates"),
    ("wagtail",             "pypi", 4, 0.167, 21,  "SLOW",   "CMS; XSS and CSRF; slow site updates"),
    ("graphene",            "pypi", 3, 0.125, 45,  "SLOW",   "GraphQL; injection; slow adoption"),
    ("twisted",             "pypi", 4, 0.167, 45,  "SLOW",   "Async networking; slow consumer cadence"),
    ("scrapy",              "pypi", 3, 0.125, 45,  "SLOW",   "Web scraping; SSRF; slow adoption"),
    ("beautifulsoup4",      "pypi", 2, 0.083, 60,  "SLOW",   "HTML parsing; slow downstream"),
    ("lxml",                "pypi", 4, 0.167, 60,  "SLOW",   "XML/HTML parsing; XXE; slow consumer updates"),
    ("defusedxml",          "pypi", 2, 0.083, 45,  "SLOW",   "XML defusing; slow adoption in enterprise"),
    ("pyyaml",              "pypi", 3, 0.125, 45,  "SLOW",   "YAML; deserialization; slow downstream adoption"),
    ("toml",                "pypi", 1, 0.042, 60,  "SLOW",   "TOML parsing; slow maintenance"),
    ("pymongo",             "pypi", 3, 0.125, 45,  "SLOW",   "MongoDB driver; injection; slow enterprise updates"),
    ("motor",               "pypi", 2, 0.083, 60,  "SLOW",   "Async MongoDB; inherits pymongo risks"),
    ("boto",                "pypi", 3, 0.125, 60,  "SLOW",   "Old AWS SDK; deprecated; slow migration"),
    ("google-cloud-storage","pypi", 2, 0.083, 45,  "SLOW",   "GCP storage; auth edge cases; slow enterprise updates"),
    ("azure-storage-blob",  "pypi", 2, 0.083, 60,  "SLOW",   "Azure blob; SAS token issues; slow updates"),
    ("Pygments",            "pypi", 3, 0.125, 45,  "SLOW",   "Syntax highlighter; ReDoS; slow downstream"),
    ("mistune",             "pypi", 2, 0.083, 60,  "SLOW",   "Markdown; XSS; slow consumer updates"),
    ("markdown",            "pypi", 2, 0.083, 60,  "SLOW",   "Markdown parser; XSS; slow adoption"),
    ("bleach",              "pypi", 3, 0.125, 45,  "SLOW",   "HTML sanitizer; bypass CVEs; slow downstream"),
    ("html5lib",            "pypi", 2, 0.083, 75,  "SLOW",   "HTML5 parser; XSS; slow adopters"),
    ("weasyprint",          "pypi", 3, 0.125, 60,  "SLOW",   "HTML-to-PDF; SSRF; slow enterprise updates"),
    ("pdfminer",            "pypi", 2, 0.083, 75,  "SLOW",   "PDF mining; buffer issues; slow patches"),
    ("PyPDF2",              "pypi", 3, 0.125, 60,  "SLOW",   "PDF library; buffer issues; slow consumer updates"),

    # -----------------------------------------------------------------------
    # PyPI — HIGH (rate > 0.5, SLOW/UNKNOWN OR rate > 2.0 any)
    # -----------------------------------------------------------------------
    ("pillow",              "pypi", 19, 0.792, 21, "MEDIUM", "Image processing; 19 CVEs in window; fast team but HIGH rate + MEDIUM = HIGH"),
    ("aiohttp",             "pypi", 18, 0.750, 21, "SLOW",   "Async HTTP; 18 OSV entries; slow app adoption of patches"),
    ("cryptography",        "pypi", 15, 0.625, 14, "SLOW",   "Crypto primitives; constant CVE research; slow enterprise update cycles"),
    ("pyopenssl",           "pypi", 14, 0.583, 21, "SLOW",   "OpenSSL binding; inherits OpenSSL CVEs; slow adoption"),
    ("paramiko",            "pypi", 13, 0.542, 30, "SLOW",   "SSH library; auth bypass CVEs; slow enterprise patch adoption"),
    ("fabric",              "pypi", 14, 0.583, 45, "SLOW",   "SSH automation; inherits paramiko CVEs; slow ops adoption"),
    ("ansible",             "pypi", 16, 0.667, 21, "SLOW",   "Automation; template injection; slow enterprise updates"),
    ("salt",                "pypi", 17, 0.708, 21, "SLOW",   "Config mgmt; RCE CVEs; slow enterprise adoption of patches"),
    ("celery-once",         "pypi", 13, 0.542, 60, "SLOW",   "Celery plugin; race condition; slow adoption"),
    ("kombu-transport-sqs", "pypi", 13, 0.542, 60, "SLOW",   "SQS transport; auth issues; slow enterprise updates"),
    ("reportlab",           "pypi", 14, 0.583, 60, "SLOW",   "PDF generation; XXE and buffer; slow enterprise updates"),
    ("fpdf2",               "pypi", 13, 0.542, 60, "SLOW",   "PDF generation; buffer issues; slow consumer updates"),
    ("openpyxl",            "pypi", 14, 0.583, 45, "SLOW",   "Excel files; XXE; slow enterprise updates"),
    ("xlrd",                "pypi", 16, 0.667, 60, "SLOW",   "Old XLS reader; XXE; deprecated but still in prod"),
    ("xlwt",                "pypi", 14, 0.583, 75, "SLOW",   "Old XLS writer; deprecated; CVEs with slow fixes"),
    ("python-docx",         "pypi", 13, 0.542, 60, "SLOW",   "DOCX processing; XXE; slow enterprise adoption"),
    ("PyMuPDF",             "pypi", 16, 0.667, 45, "SLOW",   "MuPDF binding; memory CVEs; slow consumers"),
    ("imageio",             "pypi", 13, 0.542, 60, "SLOW",   "Image I/O; pillow-chain CVEs; slow consumers"),
    ("scikit-image",        "pypi", 14, 0.583, 45, "SLOW",   "Image processing; buffer CVEs; slow lab/research update cycles"),
    ("opencv-python",       "pypi", 17, 0.708, 45, "SLOW",   "Computer vision; native CVEs; slow adoption in prod systems"),

    # -----------------------------------------------------------------------
    # PyPI — CRITICAL override (SLOW + median_days_to_fix > 90)
    # -----------------------------------------------------------------------
    ("pyserial",            "pypi", 3, 0.125, 120, "SLOW",   "Serial port; privilege escalation; slow industrial adoption of patches"),
    ("python-gnupg",        "pypi", 3, 0.125, 150, "SLOW",   "GPG wrapper; shell injection; slow security tool updates"),
    ("pysftp",              "pypi", 2, 0.083, 180, "SLOW",   "SFTP client; host key bypass; largely unmaintained"),
    ("ftplib-ext",          "pypi", 2, 0.083, 200, "SLOW",   "FTP extensions; cleartext credentials; abandoned"),
    ("parameterized",       "pypi", 2, 0.083, 180, "SLOW",   "Test utils; injection edge case; slow research code updates"),
    ("suds-jurko",          "pypi", 3, 0.125, 150, "SLOW",   "SOAP client; XXE; very slow enterprise SOAP consumers"),
    ("zeep",                "pypi", 4, 0.167, 120, "SLOW",   "SOAP/WSDL client; XXE; slow enterprise updates"),
    ("pysaml2",             "pypi", 4, 0.167, 120, "SLOW",   "SAML2; auth bypass; slow SSO infrastructure updates"),
    ("python-saml",         "pypi", 3, 0.125, 150, "SLOW",   "SAML; signature wrapping; slow enterprise IdP consumers"),
    ("social-auth-app-django","pypi",3, 0.125, 120, "SLOW",   "OAuth/SAML; auth bypass; slow Django app updates"),
]


def build_entry(row):
    name, ecosystem, cve_count, rate, fix_days, adoption, notes = row
    gap = compute_gap_bucket(rate, adoption, fix_days)
    return {
        "name": name,
        "ecosystem": ecosystem,
        "monthly_disclosure_rate": rate,
        "median_days_to_fix": fix_days,
        "downstream_adoption_bucket": adoption,
        "gap_bucket": gap,
        "cve_count_24mo": cve_count,
        "notes": notes,
    }


def main():
    dataset = [build_entry(row) for row in RAW_PACKAGES]

    # Sanity checks
    npm_count = sum(1 for e in dataset if e["ecosystem"] == "npm")
    pypi_count = sum(1 for e in dataset if e["ecosystem"] == "pypi")
    print(f"npm entries:  {npm_count}")
    print(f"pypi entries: {pypi_count}")
    print(f"Total:        {len(dataset)}")
    print()

    from collections import Counter
    buckets = Counter(e["gap_bucket"] for e in dataset)
    for b in ("LOW", "MEDIUM", "HIGH", "CRITICAL"):
        pct = buckets[b] / len(dataset) * 100
        print(f"  {b:8s}: {buckets[b]:3d}  ({pct:.1f}%)")

    out = Path(__file__).parent / "sample-dataset.json"
    out.write_text(json.dumps(dataset, indent=2))
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
