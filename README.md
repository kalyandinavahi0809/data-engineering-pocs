# Data engineering POCs

The code behind my LinkedIn posts. When a post makes a claim, the folder here has what you need to check it yourself: the scripts, the raw results and the limits of the test.

| Folder | Question | Result |
|---|---|---|
| [snowflake-compute-billing](snowflake-compute-billing) | What does Snowflake bill for one short query on Gen1, Gen2, Snowpark-optimized and Interactive warehouses? | Interactive billed 26.7x more than Gen2 |
| [snowflake-dynamic-table-schema-evolution](snowflake-dynamic-table-schema-evolution) | What does a dynamic table do when columns change in the raw table under it? | Named columns ignore a new column with no error, and nulls in a required column break every style tested |

Each folder stands alone and has its own README with setup steps, cost to run and teardown.
