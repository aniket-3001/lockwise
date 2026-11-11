# 09 · Safe-plan patterns

Each pattern replaces a risky statement shape with an ordered, verified sequence. Every step states its transaction mode, timeouts, checks and rollback, and cites the catalogue entries it relies on. Every pattern is verified by execution on a scratch server for each supported version (verification plan, section 3.5). Patterns marked *version-dependent* choose steps according to the target version's evidence.

## Equivalence relation (what "same final schema" means)
A plan is equivalent to the original migration when, after both run on copies of the same starting state:
1. **Logical schema equal.** Compared through catalog queries: tables, columns (name, type, nullability, default), constraints (kind, definition, validated), indexes (definition, valid, ready), triggers, sequences, ownership and grants on the affected objects.
2. **Ignored by definition:** column physical order, object oids, the names of auto-generated constraints and indexes, statistics, and any temporary helper object the plan declares and removes.
3. **Allowed differences,** declared per pattern and shown in the plan. Example: an expand/contract type change ends with the old column dropped in a *later* migration, so the equivalence is checked after that step; until then the plan states the intermediate state explicitly.
4. **Data equal.** Row counts and checksums over the affected columns, after mapping through the plan's declared transformation.
5. **No lost writes.** A concurrent-write test modifies rows while the plan (including its backfill and any dual-write trigger) runs; afterwards the result equals applying the same writes to the original migration's outcome.
6. Steps that depend on the application (switching reads, deploying code) are **manual steps**. They are listed with the check that confirms them, are outside the verified equivalence, and the plan is labelled "verified up to manual steps".

Common step conventions:
- **Lock budget.** Each step declares the maximum lock hold it is allowed; verification fails if observed hold exceeds it.
- **Timeouts.** A short `lock_timeout` is set per lock-acquiring step; a retry wrapper handles timeout failures with bounded, backed-off attempts.
- **Checks.** Between steps, catalog queries confirm the expected state (for example "constraint exists and is not valid").
- **Rollback.** Each step has an inverse that is safe at that point.

## P01 · Add a column with a default on a large table *(version-dependent)*
Where the server rewrites for the default: add the column without a default; set the default for new rows; backfill existing rows in batches (P12); enforce not null with P03 if required. Where the server does not rewrite: a single statement with timeouts, justified by the evidence.

## P02 · Add a not-null column
Add nullable; set default; backfill; add `CHECK (col IS NOT NULL) NOT VALID`; validate; `SET NOT NULL` (which skips the scan when a valid check exists on versions that support it); drop the redundant check.

## P03 · Set a column to NOT NULL
`CHECK … NOT VALID` → `VALIDATE CONSTRAINT` → `SET NOT NULL` → drop the check. Steps are separate transactions.

## P04 · Add a check constraint
`ADD CONSTRAINT … CHECK … NOT VALID` (brief lock) → `VALIDATE CONSTRAINT` (weaker lock, long scan).

## P05 · Add a foreign key
`ADD CONSTRAINT … FOREIGN KEY … NOT VALID` → `VALIDATE CONSTRAINT`; optionally add an index on the referencing column concurrently first (P08).

## P06 · Add a unique constraint or primary key
`CREATE UNIQUE INDEX CONCURRENTLY` → check validity → `ADD CONSTRAINT … USING INDEX`. Includes duplicate detection before the build and cleanup of an invalid index on failure.

## P07 · Change a column type *(version-dependent)*
Where the change is metadata-only or scan-only per the matrix: single step with timeouts. Otherwise expand/contract: add new column; dual-write (trigger generated from the column mapping, with the mapping function verified); backfill in batches (P12); validate equality in chunks; switch reads (application step, documented); drop trigger; drop old column in a later migration.

## P08 · Create an index
`CREATE INDEX CONCURRENTLY` outside a transaction; verify validity; on failure drop the invalid index and retry; for partitioned tables, per-partition concurrent builds then attach.

## P09 · Drop an index
`DROP INDEX CONCURRENTLY` outside a transaction, after a check that no constraint depends on it.

## P10 · Rename a column or table
Expand/contract: add the new name through a compatible mechanism (a view for table renames; a new column kept in sync for column renames); switch application versions; remove the old name in a later migration.

## P11 · Drop a column or table
Stage 1: stop reads and writes (application); stage 2: rename or mark deprecated and wait; stage 3: drop with timeouts.

## P12 · Batched backfill
Key-based batching with an index-friendly range predicate, a configurable batch size and pause, commit per batch, resumability through a progress table or key checkpoint, idempotent updates (`WHERE` clause that excludes already-updated rows), throttling by replica lag and by lock waits observed, progress output, final `VACUUM`/`ANALYZE` recommendation.

## P13 · Attach a partition
Add a matching `CHECK` constraint to the child `NOT VALID`, validate it, then `ATTACH PARTITION` (which then skips the scan), then drop the redundant check.

## P14 · Detach a partition
`DETACH PARTITION CONCURRENTLY` where the version supports it, otherwise with timeouts and retry.

## P15 · Add or change an enum value
Add value in its own transaction where the version restricts use within the same transaction; for removal or reorder, create a new type and migrate via P07.

## P16 · Large delete or update
Batched by key with commits (P12), delete order by an indexed column, vacuum guidance.

## P17 · Truncate on a busy table
Replace with batched deletes, or with a partition swap when the table is partitioned, or with `TRUNCATE` inside a short lock-timeout retry loop when the table is known to be quiet.

## P18 · Reindex or rebuild
`REINDEX … CONCURRENTLY` where supported; otherwise build a new index concurrently, swap with rename in a short step, and drop the old.

## P19 · Refresh a materialized view
`REFRESH MATERIALIZED VIEW CONCURRENTLY` requires a unique index; the plan adds one if absent.

## P20 · Add a column with a generated expression or identity
Add a plain column; backfill; add a trigger or application path for new rows; later convert if the version allows it cheaply, per evidence.

## Pattern requirements
1. Patterns are declarative documents with preconditions, steps, checks and rollbacks, so users can add their own (FR-F09).
2. A pattern is shown to a user only if its preconditions hold in the analysed context.
3. A pattern that fails verification on any supported version is disabled for that version and the failure is reported in the evidence appendix. Verification runs on scratch data; lock budgets are judged by hold class (size-independent) and the report states the sizes used.
4. Application-side steps are listed explicitly as manual steps with the check that confirms them; the tool never assumes they happened.
