# Technical details

Back to the [README](../README.md).

## Example Analytical Queries

The agent has been tested with analytical questions involving different SQL patterns.

### Record counting

Question:

```text
How many records are there?
```

Generated SQL:

```sql
SELECT COUNT(*) FROM "dataset"
```

---

### Ranking with aggregation

Question:

```text
What are the top 3 artists by average gross?
```

Generated SQL:

```sql
SELECT
    "Artist",
    AVG(
        TRY_CAST(
            REPLACE(
                REPLACE(
                    CAST("Average gross" AS VARCHAR),
                    ',',
                    ''
                ),
                '$',
                ''
            ) AS DOUBLE
        )
    ) AS "Average Gross"
FROM "dataset"
GROUP BY "Artist"
ORDER BY "Average Gross" DESC
LIMIT 3
```

This demonstrates:

- `AVG`
- `GROUP BY`
- numeric conversion
- text cleaning
- `ORDER BY`
- descending ranking
- `LIMIT`

---

### Monetary filtering

Question:

```text
Which tours had an average gross greater than $5 million?
```

Generated SQL can safely convert the text-based monetary column before applying the threshold:

```sql
SELECT
    "Tour title",
    "Average gross"
FROM "dataset"
WHERE TRY_CAST(
    REPLACE(
        REPLACE(
            CAST("Average gross" AS VARCHAR),
            ',',
            ''
        ),
        '$',
        ''
    ) AS DOUBLE
) > 5000000
```

---

### Grouping and counting

Question:

```text
How many tours are there for each year?
```

Generated SQL:

```sql
SELECT
    "Year(s)",
    COUNT(*) AS tour_count
FROM "dataset"
GROUP BY "Year(s)"
ORDER BY "Year(s)"
```

---

## Correctness and Hosting Limits

- Original CSV headers are checked before parsing; duplicate/blank headers and
  ragged rows are rejected. Lexical values remain text in the preview.
- After SQL security validation, a separate conversion check rejects unresolved
  text dates and numeric conversions that discard values, round away precision
  or overflow. Common literal `REPLACE`/`TRIM` cleanup is checked across every
  non-null value. Unverifiable conversions of derived aliases/aggregates are
  declined; use prepared columns directly or clean the input explicitly.
- Charts preserve grouping dimensions. Multiple categorical dimensions or
  duplicate categories without proven additive metrics are left in the table.
  Only simple top-level `SUM` and non-distinct `COUNT` outputs authorize an
  additive "Other" bucket. Averages, ratios and distinct counts use disclosed
  subsets instead; non-additive SQL metrics are not rendered as pie slices.
- Line/scatter charts sample evenly across the full returned range when capped,
  and disclose omitted rows and series. Samples can omit intermediate outliers.
- A rejected replacement upload pauses analysis and clears stale results and
  follow-up context. Retry the selection, select a valid CSV, or remove the
  rejected upload to explicitly resume the previous dataset.
- Default upload limit is **100 MB per CSV**, with **200 columns**. Small CSVs
  use the pandas workflow (up to **100,000 rows**); uploads above 1 MB, or
  compact CSVs exceeding the pandas budget, use a private disk-backed DuckDB
  database (up to **2,000,000 rows**). DataFrame memory reservations remain
  **128 MB per session** and **256 MB across sessions**; these do not include
  Streamlit's upload buffers or DuckDB's separate query memory budget.
  Reservations conservatively account for raw and execution copies. Preparation
  is serialized; clearing/replacing a dataset releases its reservation.
  Row/column checks and a string-memory estimate run before pandas allocation.
- Questions are limited to **2,000 characters**; combined model input is limited
  to **48,000 characters**. Sample text is shortened at **256 characters** with a
  notice. Identifiers and questions are never silently shortened. Oversized
  schemas are rejected before a provider request; explanations have the same
  input budget. Character budgets are conservative input controls, not exact
  token counts or a guarantee against provider-specific rate limits.
- Application logs record SQL length, status, timings and analysis IDs instead
  of full SQL. Exception bodies and tracebacks are suppressed because they can
  include private filter values. Dataset filenames/column normalization metadata
  may still appear; restrict access and retention for hosting logs.

Large-file preparation copies the raw CSV unchanged to a private temporary
folder and scans bounded batches (at most 5,000 rows or about 4 MB). Date and
numeric candidates must pass every batch; any ambiguity or invalid value keeps
the column as text. US date ordering evidence may appear in a later batch.
Numeric columns that require different types in different batches are kept as
text conservatively. No conversion occurs in the loader or original executor.

SQL runs against the complete typed database, opened read-only with external
access and intermediate disk spilling disabled. Displayed results are limited
to 16 MB and the existing row limit. Type-conversion checks scan full data when
needed, within the query time budget. Preview/statistical profiles retain at
most 1,000 rows from the first bounded batch: unique counts/min/max/mean are
sample statistics; row counts, null counts and SQL answers cover all rows.

Temporary storage defaults to 512 MB per dataset and 1,024 MB per process,
reserved before preparation. Loading has a 180-second time limit. Clearing,
replacement, failed preparation and session-object garbage collection remove
files; timed-out query workers retain their files until they finish. Garbage
collection is not an immediate browser-disconnect callback. Runtime directories use OS owner locks. On the next process startup/first
disk upload, application-marked crash leftovers are reaped while live owners
are skipped. Legacy unmarked temporary folders are left for host cleanup.
CSV fields over 1 MB, physical lines over 2 MB or rows over about 4 MB are
rejected so a single oversized record cannot bypass the batch budget.

This adds no paid services or dependencies. Streamlit's uploader itself holds
file bytes in memory, outside these batch controls, and free hosting still has
finite resources. A 100 MB upload limit is an acceptance ceiling, not a promise
that every file or query fits every free host. Local execution on your own
computer supports the same workflow without requiring paid hosting. Adjust
both frontend and application limits together when changing the default.
See [Streamlit upload storage](https://docs.streamlit.io/knowledge-base/using-streamlit/where-file-uploader-store-when-deleted)
and [Community Cloud resource guidance](https://docs.streamlit.io/knowledge-base/deploy/resource-limits).

Limits are configurable in `.env.example`. If changing the upload limit, also
adjust `.streamlit/config.toml` so the frontend agrees. Dataset reservations and
DuckDB connection limits are safeguards, not an operating-system memory cap;
perform bounded load tests before increasing them for a shared host.

---

## Design Principles

### Separation of Responsibilities

Each component has a focused responsibility:

```text
Data Loader
     ↓
Raw Data Profiler
     ↓
Execution Preparation (typed copy)
     ↓
Execution Data Profiler
     ↓
Query Planner
     ↓
Security Validator
     ↓
SQL Executor
     ↓
Result Processing
     ↓
Visualization + Explanation
```

---

### Defense in Depth

Security is implemented independently of the LLM.

```text
LLM Prompt
    +
Planner Rules
    +
SQLGlot AST Validation
    +
Function Allowlist
    +
Table Allowlist
    +
Limit Enforcement
    =
Safer AI-Assisted SQL Execution
```

---

### Fail Safely

Invalid or unsafe SQL is rejected instead of being executed.

---

### Schema Awareness

The AI receives information about the uploaded dataset and is instructed to use only columns that actually exist.

---

### Read-Only Analytics

The application is designed for analytical workloads and does not modify the underlying dataset.
