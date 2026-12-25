# Snowflake compute billing

What does Snowflake bill when you wake a warehouse for one short query? This POC runs the same query once on three X-Small warehouses, suspends each one, and reads the charge from Snowflake's own metering.

![Credits billed per warehouse](docs/results.png)

| X-Small warehouse | Query time | Credits billed | Compared with Gen2 |
|---|---|---|---|
| Gen1 standard | 1.5 s | 0.016667 | 0.7x |
| Gen2 standard | 1.8 s | 0.022500 | 1.0x |
| Interactive | 1.9 s | 0.600049 | 26.7x |

Measured December 24, 2026 on a Standard Edition trial in AWS US East 2 (Ohio). Raw metering output: [docs/snowsight-metering.png](docs/snowsight-metering.png).

Interactive has the lowest hourly rate of the three (0.6 credits, against 1.0 and 1.35) and the highest bill here. Standard warehouses have a 60-second minimum per start. Interactive has a one-hour minimum.

It flips with use. On rates alone, Gen2 passes the cost of a full Interactive hour after about 27 minutes of uptime.

## Run it

Run everything from this folder. You need the ACCOUNTADMIN role and a warehouse named `COMPUTE_WH` (the trial default). A run costs about 0.64 credits, plus a little on `COMPUTE_WH`. A resource monitor caps the three POC warehouses at 3 credits.

1. `sql/01_setup.sql` creates the monitor, a 10-million-row table and the warehouses.
2. `sql/02_run_test.sql` runs one query per warehouse. Run it once: every Interactive resume bills another hour.
3. `sql/03_measure.sql` reads the credits billed.
4. `sql/99_teardown.sql` removes everything.

The billing model in `billing_model.py` is tested against the measured charges:

```
pip install pytest
pytest
```

## What went wrong on the first run

The Interactive warehouse woke up during setup, before its query ran. `CREATE WAREHOUSE` makes the new warehouse current for the session, and auto-resume was on. Its first suspend also didn't hold, so it needed a second one. It ran for about two minutes and was billed for an hour.

The scripts here now keep auto-resume off for that warehouse, resume it explicitly, and switch the session back to `COMPUTE_WH`. Those three changes were made after the measured run and haven't been re-run.

## Limits

- One run per warehouse. This shows billing minimums, not performance.
- Don't compare the query times: Interactive was already awake and the other two started cold.
- Adaptive Compute isn't covered. It needs Enterprise Edition.
- Gen2 is 1.25 credits an hour on Azure, so the gap there is 28.8x.

## References

- [Interactive warehouse billing](https://docs.snowflake.com/en/user-guide/interactive)
- [Compute cost and the 60-second minimum](https://docs.snowflake.com/en/user-guide/cost-understanding-compute)
- [Gen2 warehouses](https://docs.snowflake.com/en/user-guide/warehouses-gen2)
