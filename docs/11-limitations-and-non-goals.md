# 11 · Limitations and non-goals

## Non-goals
- **Other database engines.** The project covers PostgreSQL only.
- **Running against production by default.** Writing operations target disposable servers only.
- **Application code analysis.** Lockwise does not read application source to find queries; compatibility rules operate on migration content and optional hints.
- **Deployment orchestration.** It does not run migrations on real servers or manage rollouts.
- **Query performance tuning.** It reports index and constraint effects of migrations, not general query advice.
- **Managed-service internals.** Provider-specific restrictions (extension availability, superuser limits) are noted where documented but not modelled.
- **A migration framework.** It reads the output of frameworks; it does not replace them.

## Known limitations (to be kept current)
| Area | Limitation | What the user sees |
|---|---|---|
| Dynamic SQL | Cannot be analysed | `UNKNOWN` (LW-HYG-003); hint directive available |
| Missing schema context | Context-dependent rules cannot decide | `UNKNOWN` naming the missing information |
| Unsupported shapes | Not in the support matrix | `UNKNOWN` (LW-HYG-005) |
| Estimates | Depend on hardware, concurrency and data shape; error band measured on a corpus | Labelled estimate with band; `calibrate` improves it |
| Queue model | A simplified queueing model | Labelled model |
| Server configuration | The catalogue is recorded with a stated configuration; unusual settings can change behaviour | Configuration shown in evidence; `probe` regenerates for local settings |
| Extensions and custom types | Behaviour is not in the shipped catalogue | `UNKNOWN` unless probed by the user |
| Versions | Only versions with a catalogue are supported | Error naming the available versions |
| Verification scale | Plans are verified on scratch data, not on production-size data | Reported with the sizes used |
| Application steps | Expand/contract plans need application changes the tool cannot perform | Listed as manual steps |
| Replication | Behaviour on replicas and logical subscribers is noted, not simulated | Notes (LW-OPS-001, -002) |
| Unprobed combinations | The catalogue is exact-match and finite | `UNKNOWN` naming the factor vector; see `catalogue show --coverage` |
| Parser version | The parser embodies one major version's grammar | Parse diagnostic or `UNKNOWN` naming the mismatch (05 §3.7) |
| Frozen versions | Older majors are catalogued once | Reports mark them `frozen` |
| Sampled evidence | Locks of non-transactional statements are sampled | Flagged `sampled`; supports `SAFE` only with a covering conflict probe |
| Hint directives | Dynamic SQL effects are user assertions | Labelled as user assertions; never `SAFE` |
| Static replay | Cannot interpret everything | Affected objects unknown; use `--replay container` |
| Simulation fidelity | Synthetic data and workload show mechanism, not production latency | Report says so |
| Wall-clock reproducibility | Measured timings vary run to run | Reported with variation; only data and schedules are seeded |
| Related-work claims | Comparison with other tools can go stale | Rechecked at release (01 §8) |

## Honesty about what "SAFE" means
`SAFE` means: for this exact statement shape and factor vector, in this schema context, on this server version, observed evidence shows that no traffic-blocking lock has a size-dependent or failing hold, and lock waiting is bounded by a timeout or a table known to be quiet. It does not mean the statement is safe for every workload, every configuration, or in the presence of long-running transactions that hold conflicting locks: bounding the wait limits that last risk but does not remove it, and the queue analysis reports what remains.
