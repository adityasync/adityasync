# Gitropolis

The composition is 2400 × 900, matching the metropolitan diorama proportions in `gitropolis-megacityeg-1.svg`. A single raised slab contains 42 × 9 plots, two major internal avenues, connecting streets, perimeter roads and an elevated metro.

Code is separated into `gitropolis.py` (data ingestion and CLI), `gitropolis_layout.py` (deterministic allocation and projection), and `gitropolis_city.py` (architecture, infrastructure, native animation helpers and telemetry).

Run `python3 scripts/gitropolis.py` from the repository root. The self-contained output is `assets/generated/gitropolis.svg`. Open that SVG directly in a browser to view animations. No README changes are made.

The public contribution page supplies exact per-day counts via tooltip text, joined by cell ID to ISO dates. Incomplete responses fail without overwriting the prior asset. The displayed calendar can include anonymous private contribution totals if the account exposes them publicly. No repository details are fetched.

Dates are remapped deterministically by contribution intensity: busiest days occupy downtown, moderate days a middle ring, and low-activity days the outskirts. Equal counts are ordered by date. Each plot preserves its exact date and count in an SVG title and data attributes. No synthetic contributions or occupied plots are added. Seven configurable thresholds default to 1, 4, 7, 10, 15, 20, 30. Tower heights are also modulated by zoning and capped to protect the header. `--seed` controls deterministic architecture. `--input` accepts a JSON list of `["YYYY-MM-DD", count]` pairs; `--output` changes the destination.

Structures and districts are simulation metrics explicitly marked SIM. Districts are occupied three-by-three plot groups. Contribution totals and streaks use actual daily counts. Streaks are limited to the supplied date window; a zero-count current UTC day does not end yesterday's streak.

The dedicated GitHub workflow refreshes every 12 hours once pushed. It shares the profile workflow's concurrency group to avoid simultaneous commits. GitHub schedules may be delayed.

The SVG uses declarative CSS and SMIL animation, internal reusable symbols, no scripts, and no external assets or fonts. Reduced-motion preferences disable CSS animation and hide moving vehicles. Static renderers retain buildings, windows, infrastructure and parked vehicle positions. GitHub image embedding supports declarative animation through the browser's secure animated image mode; a live GitHub/Camo render has not been verified in this session.

Validation: `python3 -m unittest discover -s scripts -p 'test_gitropolis.py'`. Tests render deterministic sparse, dense, and extended-streak distributions to `/tmp/gitropolis-*.svg` and verify date coverage and malformed-data rejection.

Known limitations: road vehicles use segment-local loops and approximate painter-order occlusion. They fade at endpoints to conceal resets rather than following a full traffic simulation. The camera is a stylized architectural projection fitted to the supplied reference. Native animations are authored for browser SVG image rendering; live GitHub/Camo rendering remains unverified.
