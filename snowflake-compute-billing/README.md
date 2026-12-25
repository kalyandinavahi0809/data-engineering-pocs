# Snowflake compute billing

What does Snowflake bill when you wake a warehouse for one short query? This POC runs the same query once on five warehouses, suspends each one, and reads the charge from Snowflake's own metering.

![Credits billed per warehouse](docs/results.png)

| Warehouse | Query time | Credits billed | Compared with Gen2 |
|---|---|---|---|
| Gen1 standard, X-Small | 1.5 s | 0.016667 | 0.7x |
| Gen2 standard, X-Small | 1.8 s | 0.022500 | 1.0x |
| Snowpark-optimized, X-Small (1x memory) | 1.5 s | 0.016667 | 0.7x |
| Snowpark-optimized, Medium (16x memory, the default) | 1.0 s | 0.100000 | 4.4x |
| Interactive, X-Small | 1.9 s | 0.600049 | 26.7x |

Measured December 24, 2026 on a Standard Edition trial in AWS US East 2 (Ohio). Raw metering output: [docs/snowsight-metering.png](docs/snowsight-metering.png).

Interactive has the lowest hourly rate here (0.6 credits) and the highest bill. Standard and Snowpark-optimized warehouses have a 60-second minimum per start. Interactive has a one-hour minimum.

Snowpark-optimized costs more because of its size and memory, not its billing minimum. At X-Small with 1x memory it billed exactly what Gen1 did. The default 16x memory starts at Medium, which works out to 6 credits an hour.

Interactive flips with use. On rates alone, Gen2 passes the cost of a full Interactive hour after about 27 minutes of uptime.

## Run it

Run everything from this folder. You need the ACCOUNTADMIN role and a warehouse named `COMPUTE_WH` (the trial default). A run costs about 0.76 credits, plus a little on `COMPUTE_WH`. A resource monitor caps the POC warehouses at 3 credits.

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

The scripts here now keep auto-resume off for that warehouse, resume it explicitly, and switch the session back to `COMPUTE_WH`. Those three changes were made after the Interactive run and haven't been re-run. The two Snowpark-optimized warehouses were measured about two and a half hours after the others.

## Limits

- One run per warehouse. This shows billing minimums, not performance.
- Don't compare the query times: Interactive was already awake, the rest started cold, and one warehouse is a Medium.
- Adaptive isn't measured. Snowflake's docs say it needs Enterprise Edition or higher, and this trial refused to create one: "Adaptive warehouse feature is not enabled." The statement is in `01_setup.sql`, commented out.
- Gen2 is 1.25 credits an hour on Azure, so the gap there is 28.8x.

## References

- [Interactive warehouse billing](https://docs.snowflake.com/en/user-guide/interactive)
- [Compute cost and the 60-second minimum](https://docs.snowflake.com/en/user-guide/cost-understanding-compute)
- [Snowpark-optimized warehouses](https://docs.snowflake.com/en/user-guide/warehouses-snowpark-optimized)
- [Adaptive warehouses](https://docs.snowflake.com/en/user-guide/warehouses-adaptive)
- [Gen2 warehouses](https://docs.snowflake.com/en/user-guide/warehouses-gen2)
