# 16 · Design decisions

Decisions that were open or contested in earlier drafts, with the choice made and the reason. A decision changes only by amending this file.

| ID | Decision | Reason |
|---|---|---|
| D-01 | **Parser binding: `pgparse` (BSD-3-Clause), pinned.** RESOLVED at M0. `pglast` was rejected because it is GPL-3.0-or-later, incompatible with the permissive project licence (NFR-L01). `pgparse` wraps libpg_query (PostgreSQL 17 grammar, release 17-6.2.2), so **the parser ceiling is PostgreSQL 17**; targets above it give `LW-E006`. It ships as source only: building from source needs a C compiler, and on Windows `libpg_query` must first be built with `nmake /f Makefile.msvc` (spiked and working). Prebuilt wheels and a container image remain a packaging task (M13). If `pgparse` becomes unmaintained, a thin own binding to libpg_query (also BSD) is the fallback. | The parser is the foundation (RULE-15); the licence had to be settled before building on it |
| D-02 | **Lookups are exact-match.** No extrapolation across factor values. Only sizes are interpolated, only for durations. | Extrapolating behaviour is how rule-list tools go wrong; it is the property that makes `SAFE` mean something |
| D-03 | **Full cross-product over relevant factors; irrelevance is a tested hypothesis.** | The alternative (a sample) leaves silent gaps; the alternative (sweeping everything) is infeasible |
| D-04 | **Verdict is computed from physical facts (hold class, lock mode, queueing), not from severities.** Estimates can raise a verdict, never lower it. | Keeps the verdict explainable and independent of tuned numbers |
| D-05 | **Unresolved context yields `UNKNOWN` with a stated worst case.** | Keeps RULE-05 while still telling the user what to fear |
| D-06 | **Unclassified tables are treated as busy.** The default table class is `unclassified`, never `quiet`. | "Nothing is safe by default" must hold for traffic as well as for evidence |
| D-07 | **Two-tier catalogue** (shipped lookup tier, on-demand raw archive). | A shipped catalogue of raw samples for many versions would exceed any reasonable package size |
| D-08 | **Durations are stored in work units and rescaled by calibration.** | Raw timings from the author's machine would be wrong everywhere else |
| D-09 | **Version tiers.** Tier 1: community-supported majors. Tier 2: older majors back to 12, frozen. | Honest about the cost of maintaining many versions; older versions still useful to users who are behind |
| D-10 | **Schema replay has two modes** (static, container). | Static replay is offline and fast but cannot cover everything; container replay is faithful but needs a runtime |
| D-11 | **Plan equality is an explicit equivalence relation** with per-pattern allowed differences (09). | An expand/contract plan cannot produce a bit-identical schema; "same final schema" had to be defined |
| D-12 | **Migration SQL is untrusted.** It is never executed outside a network-isolated container. | Pull-request migrations are attacker-controlled input in CI |
| D-13 | **Credentials never appear on the command line.** | Process lists and shell history leak them |
| D-14 | **Delivery is staged in releases** (13 §3). The product is the same; the MUST sets are per release. | Over 100 MUST requirements cannot all gate one first release |
| D-15 | **A vertical slice precedes breadth** (13, M3). | Design flaws in the verdict model and catalogue lookup should surface on two statement families, not twenty |
| D-16 | **Structural versus observed evidence.** Physical claims need observed evidence; structural evidence cannot support them. | Lets compatibility and hygiene rules exist without lying about evidence |
