# 08 · Statement support matrix

Generated from the program's data. Status: **Full** — classified, rules and evidence exist for the shape; **Partial** — common forms supported, listed forms are `UNKNOWN`; **Detected** — recognised and reported, not judged (`UNKNOWN`); **Opaque** — contents cannot be analysed.

## Data definition
| Statement family | Status | Notes |
|---|---|---|
| `CREATE TABLE` (plain, partitioned, `LIKE`, inheritance, `AS`) | Full | Locks and volume |
| `ALTER TABLE … ADD COLUMN` (all default kinds, generated, identity) | Full | Version-specific behaviour from the catalogue |
| `ALTER TABLE … DROP COLUMN` | Full | Compatibility rules |
| `ALTER TABLE … ALTER COLUMN TYPE` | Full | Type-change matrix for built-in types; domains and composite types Partial; extension types Detected |
| `ALTER TABLE … SET/DROP NOT NULL`, `SET/DROP DEFAULT`, `SET STATISTICS`, `SET STORAGE` | Full | |
| `ALTER TABLE … ADD/DROP/VALIDATE CONSTRAINT` (check, foreign key, unique, primary key, exclusion) | Full | |
| `ALTER TABLE … RENAME` (table, column, constraint) | Full | |
| `ALTER TABLE … SET LOGGED/UNLOGGED`, `SET TABLESPACE`, `SET ACCESS METHOD` | Full | |
| `ALTER TABLE … ENABLE/DISABLE TRIGGER/RULE`, row security | Partial | Lock evidence |
| `ALTER TABLE … ATTACH/DETACH PARTITION` | Full | |
| `ALTER TABLE … INHERIT/NO INHERIT`, `OF TYPE` | Partial | |
| `ALTER TABLE … REPLICA IDENTITY` | Partial | |
| `DROP TABLE`, `TRUNCATE` | Full | |
| `CREATE/DROP/REINDEX INDEX` (concurrent and not) | Full | |
| `CREATE/ALTER/DROP VIEW`, `MATERIALIZED VIEW` (refresh) | Partial | Locks on refresh; dependency listing |
| `CREATE/ALTER/DROP SEQUENCE` | Partial | |
| `CREATE/ALTER/DROP TYPE` (enum add value, rename value, drop) | Full for enums, Partial otherwise | |
| `CREATE/ALTER/DROP DOMAIN` | Partial | Constraint validation |
| `CREATE/ALTER/DROP FUNCTION`, `PROCEDURE`, `TRIGGER` | Partial | Lock and compatibility notes; bodies are Opaque |
| `CREATE/ALTER/DROP EXTENSION` | Partial | |
| `CREATE/ALTER/DROP SCHEMA` | Partial | |
| `GRANT`, `REVOKE`, role statements | Partial | Catalogue-lock notes |
| `COMMENT`, `SECURITY LABEL` | Full | Low risk, evidence-based |
| `CREATE/ALTER/DROP POLICY` | Partial | |
| `CREATE/ALTER/DROP PUBLICATION/SUBSCRIPTION` | Detected | |
| `CLUSTER`, `VACUUM`, `ANALYZE`, `REFRESH`, `LOCK`, `COPY` | Full | |
| `SET`, `RESET`, `BEGIN/COMMIT/ROLLBACK/SAVEPOINT` | Full | Used for transaction and timeout tracking |

## Data manipulation
| Statement family | Status | Notes |
|---|---|---|
| `INSERT` (values, select, on conflict) | Full | Volume, upsert target compatibility |
| `UPDATE`, `DELETE` | Full | Scope, predicates, triggers, cascades |
| `MERGE` | Partial | Volume only |
| `COPY … FROM` | Full | |
| `DO`, `EXECUTE`, dynamic SQL in functions | Opaque | `UNKNOWN`; hint directive supported |
| `SELECT` | Full for locking forms (`FOR UPDATE`), otherwise ignored | |

## Migration-file elements
| Element | Status |
|---|---|
| Ordered plain `.sql` files | Full |
| Up/down sections of common layouts | Full (down analysed on request) |
| `psql` meta-commands: `\set`, `\i`, `\include`, `\if` | Partial (resolved when local and static) |
| Template placeholders from migration tools | Detected (`UNKNOWN`) unless an adapter renders them |

## Type-change matrix coverage
Built-in types: integers, serials, numerics with precision/scale, floating point, text and variable/fixed character types with length changes, byte strings, boolean, date/time types with precision and zone changes, intervals, UUID, JSON/JSONB, arrays of the above, ranges, network types, geometric types, bit strings, enums. For each ordered pair with a defined cast, with and without `USING`, the catalogue records: no change, metadata only, scan, or rewrite, per supported version. Pairs without a cast are `UNKNOWN` unless `USING` is present and analysable.

Status describes **classification and rule support**. Whether a particular statement receives a verdict other than `UNKNOWN` also depends on the **coverage manifest** (05 §3.2): a `Full` shape with an unprobed factor vector is `UNKNOWN`.

## Schema-context sources
| Source | Use |
|---|---|
| Live read-only connection | Full fidelity; sizes and indexes from the server |
| Schema-only dump | Structure only; statistics from a statistics file |
| Replay of earlier migrations (static) | Structure reconstructed by interpreting DDL offline; limited by what is analysable |
| Replay of earlier migrations (container) | Migrations executed on a disposable container and introspected; high fidelity, needs a runtime |
| None | Shape-only verdicts; context-dependent rules return `UNKNOWN` |
