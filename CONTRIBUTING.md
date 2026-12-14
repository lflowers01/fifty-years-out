# Contributing to Fifty Years Out

This forecast stays useful only if reality can prove it wrong. Whether you're a device physicist, chip architect, labor economist, roboticist, student, or curious reader who spotted a bad assumption, you're welcome to open a Pull Request.

## What counts as verified research

Every claim in this repository ties back to a physical equation, an executable simulation, or a dated empirical source. We accept contributions in 5 categories:

1. **Primary-source literature and official data:** Peer-reviewed papers (with DOI), dated preprints (arXiv, NBER, SSRN), government statistical releases (US Census BTOS, BLS, BEA, Eurostat, OECD, UN), hardware disclosures (IEDM, ISSCC, Hot Chips, foundry roadmaps, vendor datasheets), and statutory or court filings.
2. **Empirical datasets and historical base rates:** Clean CSV or JSON series in `data/` with collection dates, sample sizes, geographic scope, and exact variable definitions.
3. **Counter-arguments and competing mechanisms:** Evidence showing why one of our causal chains (for example, entry-level hiring compression, Baumol cost shifts, or silicon microchannel limits) misses an active countervailing force.
4. **Simulation fixes and parameter sweeps:** Bug fixes, sharper physical bounds, or sensitivity checks in `simulations/` written in standard-library Python (or minimal pinned dependencies) with deterministic random seeds.
5. **Quarterly audit evidence:** Newly published numbers that test our tracked falsifiers (`P1` through `P5`) or hardware break-even gates (`Exp-1` through `Exp-5`).

## What we won't merge

- **Unsourced speculation or hype:** Opinion essays, anonymous social posts, vendor press fluff, or linear benchmark extrapolations that ignore energy, memory bandwidth, verification cost, or legal liability.
- **Silent hindsight edits:** Never overwrite a past prediction in `QUARTERLY-UPDATES.md` to make an earlier release look smarter. When new facts arrive, append a dated recalibration entry showing what we got wrong and why.
- **Broken math or non-reproducible scripts:** If your change alters a table number or probability weight, include the script update that produces the new output.

## How to submit a Pull Request

1. **Fork and branch:** Clone the repo and create a descriptive branch (such as `data/btos-2027q1-adoption` or `sim/cryo-cop-sweep`).
2. **Check reproducibility:** Run any modified scripts in `simulations/` locally with Python 3.11+ and confirm they exit cleanly.
3. **State your assumptions:** In your PR description, list the exact primary sources (with URLs or DOIs), the parameter or claim affected, and what future measurement would falsify your addition.
4. **Keep personal paths out:** Use relative repository paths in scripts and docs rather than local machine paths.

## How PRs get reviewed and folded into the timeline

Every PR goes through 3 checks:

1. **Source and unit verification:** We check that citations resolve to primary data, physical equations balance in SI units, and scripts reproduce their stated numbers from a clean run.
2. **Adversarial stress test:** We test new claims against historical base rates and competing explanations (for instance, separating interest-rate cycles from AI hiring effects, or separating peak chip TOPS from end-to-end verified task latency).
3. **Timeline and ledger integration:**
   - Minor citation additions, typo fixes, and code cleanups merge directly into `main`.
   - Empirical updates that move a scenario probability by `>= 1.0` percentage point or shift a milestone year by `>= 2` years are logged in [QUARTERLY-UPDATES.md](QUARTERLY-UPDATES.md) during the next quarterly audit, with full contributor credit in the release notes and interactive timeline.

Not ready to write a full PR yet? Open a [Verified Research Update issue](.github/ISSUE_TEMPLATE/verified-research-update.md) with the source link and the specific year or claim it challenges.
