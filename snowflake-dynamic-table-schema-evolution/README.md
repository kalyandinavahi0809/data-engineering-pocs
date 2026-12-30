# Dynamic tables on a raw table that keeps changing

Streaming tools add columns to a raw Snowflake table whenever the source does. What happens to a dynamic table built on top of it? This POC makes 13 things happen to a raw table, checks 6 ways of writing the dynamic table against each one, and builds the two alerts that cover what the dynamic table doesn't tell you.

![Results](docs/results.png)

## Results

| Change in the raw table | `SELECT *` | Named columns | `SELECT *` with a column list in CREATE |
|---|---|---|---|
| New rows only | OK | OK | OK |
| New column | Shows up | Ignored, no error | **Fails** |
| New column with a default | Rebuilds once | Ignored, no error | **Fails** |
| Column dropped | Adjusts | **Fails** | **Fails** |
| Column renamed | Rebuilds once | **Fails** | Rebuilds once, keeps the old name |
| Number widened | OK | OK | OK |
| Column dropped and re-added | Rebuilds once | Rebuilds once | **Fails** |
| Text column replaced by a number | Rebuilds once | **Fails** | **Fails** |
| Raw table replaced | Rebuilds once | Rebuilds once | Rebuilds once |
| NOT NULL relaxed, no nulls yet | OK | OK | OK |
| NOT NULL relaxed, nulls arrive | **Fails** | **Fails** | **Fails** |
| Schema evolution: JSON has a new field | Shows up | Ignored, no error | **Fails** |
| Schema evolution: JSON is missing a required field | **Fails** | **Fails** | **Fails** |

"Rebuilds once" is one full reload (`REINITIALIZE` in refresh history), then back to incremental. A failed dynamic table keeps answering queries with its old rows.

The other three styles behaved like `SELECT *`. `SELECT * EXCLUDE (...)` matched it in every case. `SELECT *, expression AS alias` also rebuilds once for any new column. `REFRESH_MODE = FULL` failed in the same two cases. All 78 results: [results/measured_2026-12-29.csv](results/measured_2026-12-29.csv), and the Snowflake output: [docs/snowsight-results.png](docs/snowsight-results.png).

## What I'd do with this

The first dynamic table on raw usually cleans and joins, so name the columns there. Then cover the two gaps:

- **`RAW_COLUMN_ALERT`** compares the raw table with the last version you reviewed. It reports columns that are new, gone or defined differently.
- **`REFRESH_FAILED_ALERT`** reports failed dynamic table refreshes.

A new column isn't lost while you decide. Raw still has it, and adding it to the query brought back the values that had already landed. That only works while raw keeps that history.

If a raw column is NOT NULL, schema evolution can relax it by itself, and the first null then breaks the dynamic table with only an "internal error 300010". Wrapping the column in `NULLIF(col, '')` from the start avoided the failure here. Keeping raw columns nullable should avoid it too.

Both alerts were tested by breaking a small pipeline on purpose: 18 of 18 checks passed, and the column alert also fired on a one-minute schedule ([docs/alert-tests.png](docs/alert-tests.png)).

## Run it

You need a Snowflake account with the ACCOUNTADMIN role. A free trial works. Paste each file into a Snowsight SQL file and choose **Run all**.

1. `sql/01_setup.sql` creates a warehouse with a 3-credit cap, 100,000 random rows and the test definitions.
2. `sql/02_procedures.sql` creates the test harness.
3. `sql/03_run_cases.sql` runs all 78 combinations. It took 13.5 minutes on an X-Small.
4. `sql/04_results.sql` prints the results table and the error text behind every failure.
5. `sql/05_alerts.sql` builds a small pipeline and both alerts. Needs steps 1 and 2 only.
6. `sql/06_test_alerts.sql` breaks that pipeline and checks the alerts. Run step 5 again before repeating it.
7. `sql/99_teardown.sql` removes everything.

One full pass used about 0.45 credits. Measured December 29, 2026 on a Standard Edition trial in AWS US East 2 (Ohio).

## Using the alerts on your own tables

- Put your raw tables in `WATCHED_TABLES` with the time to start watching from, then call `ACCEPT_COLUMNS('YOUR_TABLE')` once to save the starting point. Call it again after each review.
- The scripts assume one schema, `DT_EVOLUTION_POC.POC`. Change that name and the `DEVICE_EVENTS%` filter in `05_alerts.sql`.
- Alerts start suspended. Turn them on with `ALTER ALERT ... RESUME`.
- They write to the `ALERT_LOG` table. For email, add a `SYSTEM$SEND_EMAIL` call to the action, which needs an email notification integration. I haven't tested that part.
- Mind the schedule. Each check can wake the warehouse for at least 60 seconds, so every 5 minutes costs far more than the hourly default here.

## What went wrong along the way

`CREATE TABLE ... CLONE` didn't copy `ENABLE_SCHEMA_EVOLUTION`. My first schema evolution case loaded its rows, never added the column, and looked like a pass. The harness now sets it on every clone, and `04_results.sql` lists any case whose setup step failed.

The refresh alert also failed a check when I ran the test twice: it reported failures left over from the first run. It now ignores anything from before `WATCHING_SINCE`.

## Limits

- Schema evolution is triggered with JSON file loads, not a live Kafka or Openflow stream.
- The 78 combinations use single-table queries. The alert pipeline adds one lookup join. Aggregations and window functions aren't covered.
- Refreshes are triggered by hand so each step can be checked.
- 100,000 rows is enough to see what happens, not to measure what a rebuild costs on a large table.

## References

- [Schema evolution with SELECT * in dynamic tables](https://docs.snowflake.com/en/user-guide/dynamic-tables/modify)
- [Table schema evolution](https://docs.snowflake.com/en/user-guide/data-load-schema-evolution)
- [Troubleshooting dynamic table refreshes](https://docs.snowflake.com/en/user-guide/dynamic-tables/troubleshooting)
- [Snowflake alerts](https://docs.snowflake.com/en/user-guide/alerts)
