# 07 · Rule catalogue

This file is the human-readable form of the rule definitions; the program generates it. Each rule has: an identifier, the statement shapes it examines, the condition, a default severity, the evidence it cites, and the remedy. Severities can be changed by policy. All rules are evaluated against the target server version's catalogue; some conditions depend on the version and are noted.

Severity: **INFO** < **WARN** < **DANGER** < **BLOCK**.

## Tables (LW-TBL)
| ID | Trigger and condition | Default | Remedy |
|---|---|---|---|
| LW-TBL-001 | `ADD COLUMN` with a volatile default (rewrites the table; every version) | BLOCK | Add the column without a default, backfill in batches, then set the default |
| LW-TBL-002 | `ADD COLUMN` with a non-volatile default (constant or stable). Evidence decides per version and factor vector: metadata-only (INFO) or rewrite (BLOCK, e.g. some domain-typed defaults or frozen-tier versions) | per evidence | If it rewrites: as LW-TBL-001 |
| LW-TBL-003 | `ADD COLUMN … NOT NULL` without a default on a non-empty table | BLOCK (fails) | Add nullable, backfill, then enforce with a validated check and set not null |
| LW-TBL-004 | `ADD COLUMN` that is a generated stored column (rewrites) | BLOCK | Add a plain column, backfill, add a trigger or application write path |
| LW-TBL-005 | `ADD COLUMN … GENERATED … AS IDENTITY` on a populated table (existing rows must be assigned values; rewrites on every probed version, to be confirmed by evidence) | BLOCK per evidence | Add a plain column, backfill from a sequence in batches, then attach the identity or sequence default (P20) |
| LW-TBL-006 | `DROP COLUMN` still referenced by running code | DANGER | Two-phase removal: stop using, then drop; see compatibility rules |
| LW-TBL-007 | `RENAME` of a table or column | DANGER | Expand/contract with a compatible view or trigger |
| LW-TBL-008 | `ALTER COLUMN TYPE` requiring a rewrite (type-change matrix) | BLOCK | Expand/contract with a new column and backfill |
| LW-TBL-009 | `ALTER COLUMN TYPE` that needs only a scan or a metadata change | WARN or INFO per matrix | Evidence cited; may allow with timeouts |
| LW-TBL-010 | `SET NOT NULL` without a prior validated check constraint (scans under lock; some versions skip the scan when a valid check exists) | DANGER | Add `CHECK (col IS NOT NULL) NOT VALID`, validate, then `SET NOT NULL` |
| LW-TBL-011 | `SET DATA TYPE` with a changed collation or storage on indexed columns | BLOCK | Rewrite plan |
| LW-TBL-012 | `SET TABLESPACE`, `SET LOGGED/UNLOGGED` (rewrites) | BLOCK | Copy-based plan |
| LW-TBL-013 | `ALTER TABLE … ADD PRIMARY KEY` without an existing unique index | BLOCK | Build a unique index concurrently, then attach |
| LW-TBL-014 | `ALTER TABLE` combining several subcommands where the worst one dominates | per subcommand | Split into separate statements |
| LW-TBL-015 | `REINDEX` or `CLUSTER` or `VACUUM FULL` on a busy table | BLOCK | Concurrent alternatives |
| LW-TBL-016 | `TRUNCATE` on a busy table or one referenced by foreign keys | BLOCK | Batched delete or partition swap |
| LW-TBL-017 | `DROP TABLE` with dependents or recent use | DANGER | Rename-then-drop with a delay |
| LW-TBL-018 | Changing the default of a column | INFO | Existing rows unaffected; evidence cited |
| LW-TBL-019 | `ALTER TABLE … ENABLE/DISABLE TRIGGER` | WARN | Lock evidence |
| LW-TBL-020 | `CREATE TABLE … LIKE` / `CREATE TABLE AS` volume | INFO | Size estimate |

## Indexes (LW-IDX)
| ID | Trigger and condition | Default | Remedy |
|---|---|---|---|
| LW-IDX-001 | `CREATE INDEX` without `CONCURRENTLY` on a non-trivial table | DANGER | `CREATE INDEX CONCURRENTLY` outside a transaction |
| LW-IDX-002 | `CREATE INDEX CONCURRENTLY` inside a transaction block (fails) | BLOCK | Run outside the transaction; configure the migration tool |
| LW-IDX-003 | Concurrent build with no check for leftover invalid index on retry | WARN | Drop invalid, retry; include in plan |
| LW-IDX-004 | `CREATE UNIQUE INDEX` on existing data that may contain duplicates | DANGER | Detect duplicates first; concurrent build; handle failure |
| LW-IDX-005 | `DROP INDEX` without `CONCURRENTLY` on a busy table | WARN | Concurrent drop |
| LW-IDX-006 | `DROP INDEX` of an index used by a constraint or by queries (when statistics are provided) | DANGER | Confirm usage |
| LW-IDX-007 | Duplicate or redundant index introduced | WARN | Remove the redundant one |
| LW-IDX-008 | Missing index on a new foreign-key column of a referenced-delete path | WARN | Add concurrent index |
| LW-IDX-009 | Index on a partitioned table (cannot be built concurrently on the parent in some versions) | per matrix | Per-partition build then attach |
| LW-IDX-010 | `REINDEX` without `CONCURRENTLY` | DANGER | Concurrent reindex where supported |
| LW-IDX-011 | Expression or predicate index using non-immutable functions | BLOCK (fails) | Immutable wrapper |
| LW-IDX-012 | Very large index build memory and disk requirement | INFO | Estimate shown |

## Constraints (LW-CON)
| ID | Trigger and condition | Default | Remedy |
|---|---|---|---|
| LW-CON-001 | `ADD FOREIGN KEY` validating existing rows (scans under lock on both tables) | DANGER | `NOT VALID`, then `VALIDATE CONSTRAINT` |
| LW-CON-002 | `ADD CHECK` validating existing rows | DANGER | `NOT VALID`, then `VALIDATE CONSTRAINT` |
| LW-CON-003 | `ADD UNIQUE` building its own index under lock | BLOCK | Concurrent unique index, then `ADD CONSTRAINT … USING INDEX` |
| LW-CON-004 | `ADD EXCLUDE` | BLOCK | Evidence-based; plan if available |
| LW-CON-005 | `VALIDATE CONSTRAINT` lock profile (share-update-exclusive; version-specific for foreign keys) | WARN | Timeouts, off-peak |
| LW-CON-006 | `NOT VALID` constraint left unvalidated | INFO | Schedule validation |
| LW-CON-007 | Dropping a constraint that backs a foreign key or an upsert target | DANGER | Check dependents |
| LW-CON-008 | Deferrable settings changing semantics | WARN | Review |
| LW-CON-009 | `ON DELETE CASCADE` introduced on a large child table | WARN | Cascade volume estimate |

## Locks and timeouts (LW-LCK)
| ID | Trigger and condition | Default | Remedy |
|---|---|---|---|
| LW-LCK-001 | Statement that must acquire a traffic-blocking lock on a busy or unclassified table with no (or too long a) lock timeout: it can queue behind a long-running query and then block all traffic behind it. Not raised for locks that do not conflict with ordinary reads and writes | DANGER | `SET LOCAL lock_timeout`; retry wrapper |
| LW-LCK-002 | Statement timeout missing for statements holding strong locks | WARN | Set a bound |
| LW-LCK-003 | Migration file wrapped in one transaction accumulates strong locks across statements | DANGER | Split; per-statement transactions |
| LW-LCK-004 | Strong lock held while a slow data statement follows in the same transaction | BLOCK | Reorder or split |
| LW-LCK-005 | *Retired; merged into LW-LCK-001. Identifier is not reused.* | — | — |
| LW-LCK-006 | Idle-in-transaction timeout missing around migration sessions | INFO | Set |
| LW-LCK-007 | `LOCK TABLE` explicit strong mode | DANGER | Avoid or time-box |
| LW-LCK-008 | Multiple tables locked in inconsistent order (deadlock risk) | WARN | Consistent order |
| LW-LCK-009 | Advisory-lock based migration runner contention | INFO | Note |

## Data changes (LW-DAT)
| ID | Trigger and condition | Default | Remedy |
|---|---|---|---|
| LW-DAT-001 | `UPDATE` or `DELETE` without a predicate on a large table | DANGER | Batched backfill |
| LW-DAT-002 | One large transaction updating many rows (locks, WAL, bloat) | DANGER | Batches with commits |
| LW-DAT-003 | Update triggers fire per row on a large update | WARN | Disable thoughtfully or batch |
| LW-DAT-004 | Cascading deletes or updates amplify volume | WARN | Estimate cascade |
| LW-DAT-005 | `INSERT … SELECT` of large volume in one statement | WARN | Batches |
| LW-DAT-006 | Update that rewrites every row (bloat) with no vacuum plan | WARN | Maintenance step in plan |
| LW-DAT-007 | Non-deterministic or time-dependent data change | WARN | Make deterministic |
| LW-DAT-008 | `COPY` into a busy table in one transaction | WARN | Batches |

## Compatibility (LW-CMP)
| ID | Trigger and condition | Default | Remedy |
|---|---|---|---|
| LW-CMP-001 | Rename or drop breaks old application versions during rollout | DANGER | Expand/contract |
| LW-CMP-002 | Column made `NOT NULL` while old code may write nulls | DANGER | Stage the change |
| LW-CMP-003 | Type narrowed or changed incompatibly for old readers | DANGER | New column |
| LW-CMP-004 | Enum value removal or reorder | DANGER | New type |
| LW-CMP-005 | Default or constraint change alters upsert behaviour | WARN | Review |
| LW-CMP-006 | View, function or trigger dependent on the changed object | WARN | Dependency listing |

## Partitions and inheritance (LW-PRT)
| ID | Trigger and condition | Default | Remedy |
|---|---|---|---|
| LW-PRT-001 | `ATTACH PARTITION` without a pre-validated matching check constraint (scans under lock) | DANGER | Add check `NOT VALID`, validate, then attach |
| LW-PRT-002 | `DETACH PARTITION` without `CONCURRENTLY` on a busy parent | DANGER | Concurrent detach where available |
| LW-PRT-003 | `ALTER` on a partitioned parent propagating to many partitions under lock | DANGER | Per-partition changes |
| LW-PRT-004 | Default partition scan on attach | WARN | Evidence |
| LW-PRT-005 | Inheritance children affected by parent change | WARN | Listing |

## Operations (LW-OPS)
| ID | Trigger and condition | Default | Remedy |
|---|---|---|---|
| LW-OPS-001 | Large WAL volume expected (replica lag) | WARN | Throttle; schedule |
| LW-OPS-002 | Logical replication: DDL not replicated or replica identity missing | WARN | Plan the order |
| LW-OPS-003 | Extension create/alter/drop on a busy server | WARN | Review |
| LW-OPS-004 | Role and grant changes locking catalogs | INFO | Review |
| LW-OPS-005 | `VACUUM`/`ANALYZE` needed after bulk change | INFO | Add to plan |
| LW-OPS-006 | Runner-mode conflict other than index builds: `VACUUM`, `CREATE/DROP DATABASE`, `ALTER TYPE … ADD VALUE` (on versions that forbid it), or `REINDEX CONCURRENTLY` in a file the runner wraps in a transaction. (Concurrent index builds are LW-IDX-002) | BLOCK | Configure the runner or split the file |
| LW-OPS-007 | `CREATE INDEX CONCURRENTLY` / validation duration exceeds replication horizon | WARN | Monitor |

## Hygiene (LW-HYG)
| ID | Trigger and condition | Default | Remedy |
|---|---|---|---|
| LW-HYG-001 | Statement not rerunnable (`IF [NOT] EXISTS` missing) | INFO | Add guards |
| LW-HYG-002 | Down migration loses data silently | WARN | Document or refuse |
| LW-HYG-003 | Dynamic SQL cannot be analysed | WARN (verdict `UNKNOWN`) | Provide a hint directive |
| LW-HYG-004 | Unresolved `psql` variable or include | WARN (`UNKNOWN`) | Provide value |
| LW-HYG-005 | Unsupported statement shape | WARN (`UNKNOWN`) | See the support matrix |
| LW-HYG-006 | *Retired; a suppression without a reason is configuration error `LW-C002`. Identifier is not reused.* | — | — |

## Rule requirements
1. Every rule has a stable identifier that is never reused; retired rules stay listed.
2. Every rule declares its **evidence kind**. *Physical* rules (locks, rewrites, scans, WAL, duration, failure) cite observed catalogue evidence for each version they apply to; if a version has no evidence for the exact shape and factor vector, the rule yields `UNKNOWN` for that version. *Structural* rules (hygiene, compatibility, policy) cite their documented basis and test, and cannot make physical claims.
3. Every physical rule has positive and negative tests against real servers. Structural rules have unit tests with hand-verified examples.
4. A rule that depends on version-specific behaviour states the versions in its documentation, generated from its evidence records.
5. **Verdict impact.** Only physical rules and the context-resolution logic influence verdicts (05 §4). Structural rules produce findings with severities but never change a verdict.
6. **Severity defaults for physical rules** follow the verdict: `UNSAFE`→`BLOCK`, `RISKY`→`DANGER`. Lowering a default below this needs a recorded reason in the rule definition.

## Known tension: severities in this table
The severities listed above were assigned per rule. Where a rule's listed severity and the verdict algorithm disagree (for example a physical rule listed `DANGER` whose evidence says the hold is size-dependent and so `UNSAFE`), the generated catalogue uses the algorithm's result and this table is corrected when the rule is implemented (M4). The invariant test in 05 §4.4 detects any remaining mismatch.
