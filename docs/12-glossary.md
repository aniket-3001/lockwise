# 12 · Glossary

| Term | Meaning |
|---|---|
| **Backfill** | Updating existing rows in controlled batches to populate a new column or value. |
| **Blocked session** | A session waiting for a lock held or queued by another. |
| **Busy table** | A table classed (by configuration or statistics) as carrying significant concurrent traffic. |
| **Catalogue** | The shipped set of observation records describing what real servers did for each statement shape. |
| **Context** | The schema, statistics and configuration against which a statement is judged. |
| **Disposable server** | A server the tool created, or a verified scratch database, where writing is permitted. |
| **Evidence** | A catalogue record cited by a finding. |
| **Expand/contract** | A staged change: add the new structure, move data and traffic, then remove the old structure. |
| **Interlock** | A check that prevents writing to a non-disposable target. |
| **Lock budget** | The maximum lock hold a step may have. |
| **Lock queue** | The ordered set of sessions waiting for locks; a waiting strong lock request blocks later weaker requests. |
| **Lock timeout** | A server setting that aborts a statement if it cannot acquire its lock in time. |
| **Pattern** | A declarative safe-plan description replacing a risky shape. |
| **Probe** | A templated experiment run on a real server to observe behaviour. |
| **Rewrite** | The server writing a new copy of a table or index. |
| **Rule** | A small unit that examines statements and produces findings with evidence and a remedy. |
| **Scan under lock** | The server reading all rows of a table while holding a lock, for example to validate a constraint. |
| **Shape** | The classification of a statement by kind and relevant options, used to look up evidence. |
| **Verdict** | `SAFE`, `RISKY`, `UNSAFE` or `UNKNOWN`, computed from physical facts by the algorithm in 05 §4. |
| **Factor / factor vector** | A table or statement property that can change a statement's outcome / the values of all relevant factors for one case. |
| **Coverage manifest** | The generated list of every (version, shape, factor vector) the catalogue probed; anything outside it is `UNKNOWN`. |
| **Traffic-blocking lock** | A lock mode that conflicts with ordinary reads or writes (`SHARE` and stronger). |
| **Hold class** | `CONSTANT`, `SIZE_DEPENDENT` or `FAILS`: how a lock's hold time scales with data size, from the catalogue. |
| **Worst case** | The most severe verdict across all possible values of unresolved context; shown beside an `UNKNOWN`. |
| **Observed / structural evidence** | Catalogue-backed measurement / a deterministic property of the statement. Only observed evidence supports physical claims. |
| **Runner mode** | How the migration tool executes a file: single transaction, per statement, or annotated. |
| **Behavioural setting** | A server setting that changes outcomes (not just speed), e.g. the session time zone. |
| **Work unit** | A duration expressed relative to a fixed calibration micro-benchmark, so it can be rescaled to a machine. |
| **Frozen tier** | Older major versions catalogued once at their final minor release. |
| **Contested record** | A catalogue record whose independent signals disagree; unusable as evidence. |
| **Known-answer suite** | Harness tests whose outcomes are certain by construction. |
| **Verified plan** | A plan that ran successfully on a scratch server and passed every check. |
