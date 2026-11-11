# 17 · Design audit

An adversarial review of the first draft of this documentation set: does the idea hold, do the parts agree, and is it one product? Each finding has a severity (**Critical** = would make the product wrong or unbuildable; **Major** = a gap or contradiction a builder would hit; **Minor** = polish), the fix, and where the fix lives.

## A. Does the central idea hold?

| # | Sev | Finding | Fix | Where |
|---|---|---|---|---|
| A1 | Critical | **The catalogue was both oracle and test.** Predictions come from catalogue lookups; the prediction-vs-server suite (L3) re-observed with the same harness and probe templates. For exact-match shapes that is a tautology, and a harness defect would make everything agree on a wrong answer. | The harness is validated by a known-answer suite (L0) and by two independent signals per observation. L3 now tests the *pipeline* (classifier, factor extraction, schema context) on independently generated schemas against fresh observation. | 05 §3.4, 10 §1, §3.1 |
| A2 | Critical | **"Probes parameterised by table properties" did not say how a lookup handles an unprobed combination.** Interpolating factors is how rule-list tools fail; the product's promise needs the opposite. | Exact-match lookups; full cross-product over relevant factors; irrelevance is a tested hypothesis; a coverage manifest is shipped; unprobed means `UNKNOWN`. | 05 §3.1–3.2, D-02, D-03 |
| A3 | Critical | **`SAFE`, `RISKY`, `UNSAFE` were defined only in prose and by severities that overlapped** (for example `CREATE INDEX` was shown `RISKY`/`DANGER` while `ADD COLUMN` rewrites were `UNSAFE`/`BLOCK` without a rule connecting them). Two builders would implement different verdicts. | A precise verdict algorithm based on lock modes, hold class and queueing, with a migration verdict rule. Severity is separate and cannot change a verdict. | 05 §4, 04 RULE-01, D-04 |
| A4 | Critical | **Missing context was `UNKNOWN`, but unhelpfully.** With no statistics, nearly every real statement is `UNKNOWN`, making the tool fail on first contact. | `UNKNOWN` now carries a worst case, and statements are evaluated across all possible values of the missing factor: if they agree, the verdict stands. | 05 §4.2, D-05 |
| A5 | Major | **Durations cannot ship as measured.** Timings on the author's hardware are wrong on the user's. | Work units from a calibration micro-benchmark; byte-based models; widened band beyond probed sizes. | 05 §3.5, D-08 |
| A6 | Major | **Behaviour depends on server settings the docs ignored** (time zone for `timestamp` rewrites, `wal_level`, and so on). | Behavioural settings are part of a record and of the context; unset ones give `UNKNOWN`. | 05 §7.3, 06 |
| A7 | Major | **Detecting locks of statements that cannot run in a transaction** (`CONCURRENTLY`) was not possible by the stated method ("read the lock view before commit"). | Sampling method flagged `sampled`, backed by continuous conflict probes; sampled evidence alone cannot support `SAFE`. | 05 §3.3 |
| A8 | Major | **The parser embodies one PostgreSQL version's grammar.** Targets older or newer can disagree on syntax. | Documented behaviour for both directions; supported versions never exceed the parser. | 05 §3.7, D-01 |
| A9 | Major | **The shipped catalogue size target (50 MiB per version) is too large.** | Two-tier catalogue; lookup tier ≤ 5 MiB per version. | 05 §3.6, 03 NFR-P03 |
| A10 | Major | **"Supported from 12" is out of step with community support,** and the catalogue cost grows with every version. | Version tiers: supported versions fully maintained, older frozen. | 05 §3.6, D-09 |
| A11 | Major | **Plan equality was undefined.** An expand/contract plan changes column order, drops and recreates objects, and adds a column that never existed in the original. | An explicit equivalence relation with per-pattern allowed differences, a concurrent-write test, and manual application steps stated rather than assumed. | 09, 05 §8, D-11 |
| A12 | Major | **Verification of plans on scratch data is not evidence about production-size behaviour.** | The report states the sizes used; the budget check uses hold classes (size-independent) rather than the scratch timings. | 05 §4, 11 |
| A13 | Major | **Queueing behaviour was claimed for `SHARE UPDATE EXCLUSIVE`,** which does not block ordinary traffic and so cannot cause a pile-up. | FR-C07 and LW-LCK rules restricted to traffic-blocking locks. | 02, 07 |
| A14 | Major | **The example configuration defaulted tables to `quiet`,** which would make unprofiled tables look safe, contradicting RULE-01's spirit. | Default class is `unclassified`, treated as busy. | 06 §2, D-06 |

## B. Do the parts agree?

| # | Sev | Finding | Fix |
|---|---|---|---|
| B1 | Major | AC-02 compared PostgreSQL 10 with 16, but the supported range starts at 12, so the example was unsupported and, with the rewrite behaviour of a constant default gone on every supported version, no longer discriminated. | Rewritten around `DETACH PARTITION CONCURRENTLY`, which is a real cross-version difference. |
| B2 | Major | LW-TBL-002 described a rewrite on "a version where it rewrites", but no supported version rewrites for constant defaults. | Reworked as an evidence-based `INFO` rule for non-volatile defaults, with the version-specific caveat retained for domain defaults and frozen tiers. |
| B3 | Major | LW-LCK-001 and LW-LCK-005 flagged the same condition; LW-IDX-002 and LW-OPS-006 overlapped; LW-HYG-006 duplicated error `LW-C002` and was both a finding and a config error. | LCK-005 retired and merged; OPS-006 narrowed; HYG-006 retired in favour of `LW-C002`. Retired identifiers are listed, not reused. |
| B4 | Major | LW-TBL-005's remedy ("Evidence-based; version-specific") told the user nothing. | Concrete remedy. |
| B5 | Major | Rules for compatibility and hygiene cannot cite observed evidence yet RULE-02 demanded catalogue evidence for every finding. | Two evidence kinds (observed, structural); physical claims need observed. |
| B6 | Major | Rule requirement 3 demanded tests "against real servers" for rules that have no server-side behaviour. | Applies to rules that make physical claims. |
| B7 | Major | `FR-C05` asked the tool to "detect whether the runner wraps the file in a transaction", which cannot be detected from a file. | Runner mode comes from configuration or adapter; otherwise unresolved. New `FR-A11`. |
| B8 | Major | The exit-code table did not say what to return when findings and `UNKNOWN` coexist, nor error precedence. | Precedence defined. |
| B9 | Major | Policy `forbid` used free text (`"TRUNCATE on busy"`). | Structured grammar. |
| B10 | Major | Credentials could be passed in connection URLs on the command line, contradicting RULE-09's spirit. | `LW-C005` and `FR-H06`. |
| B11 | Major | Baselines (`FR-G09`) had no fingerprint definition, so they could not survive line shifts. | Fingerprint specified. |
| B12 | Major | Diff mode with replay-built context: changed files depend on unchanged earlier ones. | Context is built from all earlier migrations; only changed files are reported. |
| B13 | Minor | Section numbering in the interfaces file ("4a", "5a") and a missing `LW-C`/`LW-E` registry. | Renumbered; error catalogue created. |
| B14 | Minor | `--include-down` was required by FR-A04 but absent from options. | Added. |
| B15 | Minor | The catalogue entry identifier format was never specified though `explain` takes one. | `CAT-<major>-<FAMILY>-<NNNN>`. |
| B16 | Minor | The mutation-testing tool does not run on Windows, while portability promised Windows. | Mutation testing runs on Linux CI only; stated. |
| B17 | Minor | "Process start under 1 second" is at risk from heavy imports. | Lazy imports required; target kept. |

## C. Is it one product, and is it novel?

| # | Sev | Finding | Fix |
|---|---|---|---|
| C1 | Major | **No statement of how this differs from existing tools,** so "novel" was an assertion. | Related-work section and an explicit differentiation claim, to be re-verified before release. |
| C2 | Major | **Scope: over 100 MUST requirements and 17 milestones gate one release,** and nothing worked until M4. | Release staging; a vertical slice before breadth; some MUSTs rescoped. |
| C3 | Major | **Full type-change matrix over all castable pairs × sizes × versions** is combinatorially large. | Classification is size-independent (file identifiers and scan counters), so pairs are probed at one small size; durations only for representative pairs. |
| C4 | Minor | Simulation, plan verification and catalogue share infrastructure but were described separately; the dependency was implicit. | Component dependency order stated and lint-enforced. |

## D. Residual risks accepted

- The cross-product probe volume may still be large; the coverage manifest and the `UNKNOWN` default make an incomplete catalogue safe rather than wrong.
- Related-work claims depend on other projects' current state; they must be rechecked before release.
- Sampled lock evidence is weaker than exact evidence; the model only lets it support `SAFE` with a covering conflict probe.

## E. Next audit
Repeat this review at the end of M3 (vertical slice), because that is the first point where the verdict model meets real data.
