# 🤖 AI Data Analyst Agent

[![Test](https://github.com/Dark-Frost009/ai-data-analyst-agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Dark-Frost009/ai-data-analyst-agent/actions/workflows/ci.yml)

[**Open the live demo**](https://groq-data-analyst.streamlit.app/) — access code required.

An AI-powered data analysis application that allows users to upload CSV datasets and ask analytical questions using natural language.

The application converts natural-language questions into DuckDB-compatible SQL using Groq, validates the generated SQL through an independent security layer, executes the validated query with DuckDB, and presents the results with tables, visualizations, and AI-generated explanations.

---

## 🎬 Preview

A real run on the live app: upload a messy employee CSV, ask *"How many employees joined after 2022?"* in plain English, and get an AI-written insight, the result table and the SQL that produced it.

<p align="center">
  <img src="docs/images/demo.gif" alt="Demo: uploading a CSV, asking a question in plain English, and getting an insight, a result table and the generated SQL" width="100%">
</p>

> **Note:** The live demo needs an access code (it protects the AI usage quota), and the free host may take a moment to wake up if nobody has visited recently. The recording and screenshots here are taken from the actual deployed app.

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/01-home.png" alt="Home screen with the CSV upload sidebar"><br>
      <sub><b>1. Upload a CSV</b> from the sidebar to activate the analyst.</sub>
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/02-dataset-overview.png" alt="Dataset overview showing 1,020 rows, 12 columns, 211 missing values and a data preview"><br>
      <sub><b>2. Dataset overview</b>: row, column and missing-value counts, plus a data preview.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/03-dataset-profile.png" alt="Dataset profile table with pandas type, inferred type, null count and unique values per column"><br>
      <sub><b>3. Dataset profile</b>: inferred types, nulls and unique values for every column.</sub>
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/04-ask-a-question.png" alt="Question box with 'How many employees joined after 2022?' and the Analyze button"><br>
      <sub><b>4. Ask in plain English</b> and click Analyze.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/05-key-insight.png" alt="Key Insight section with summary, key value of 445, comparison and limitations"><br>
      <sub><b>5. Key insight</b>: a summary, the key value and the limitations of the result.</sub>
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/06-query-result-sql.png" alt="Query result of 445 employees and the generated DuckDB SQL"><br>
      <sub><b>6. Result and generated SQL</b>: the validated query that DuckDB ran.</sub>
    </td>
  </tr>
</table>

---

## 🚀 Features

### 📊 Natural-Language Data Analysis

Ask questions about an uploaded dataset using plain English instead of writing SQL manually.

Example questions:

```text
How many records are there?
```

```text
What are the top 3 artists by average gross?
```

```text
Which tours had an average gross greater than $5 million?
```

```text
Which year had the highest total gross?
```

```text
Show the average gross by artist.
```

The application dynamically generates SQL based on the uploaded dataset's schema.

### 💬 Session-Local Follow-Up Questions

After a successful analysis, ask a follow-up such as "Now show only the
top 2." The planner receives up to three prior successful question and
validated-SQL pairs from the current browser session.

Conversation context is bounded, can be cleared from the sidebar, and is
automatically reset when the active dataset changes. It is not durable
storage, and every new SQL statement still passes the full validation and
execution pipeline.

---

### 🧠 AI-Powered SQL Generation

The application uses **Groq** to translate natural-language analytical questions into DuckDB-compatible SQL.

The Query Planner:

- Understands analytical intent.
- Inspects the profile of the prepared execution DataFrame.
- Uses only columns that exist in the dataset.
- Preserves exact column names.
- Generates read-only SQL.
- Handles aggregation, filtering, grouping, ordering, ranking, and limits.
- Handles numeric values stored as text.
- Handles currency-formatted values.
- Uses normalized datetime columns directly and treats remaining text dates conservatively.
- Applies deterministic corrections for explicit monetary thresholds.

The LLM is responsible for generating the analytical query, while security validation is handled independently.

---

### 🛡️ SQL Security Validation

Generated SQL is treated as **untrusted input**.

Before execution, every generated query passes through a dedicated SQL security validation layer.

The security layer uses **SQLGlot** to parse SQL into an Abstract Syntax Tree (AST) and validates the query against the application's safety rules.

The validator checks:

- SQL statement type
- Table references
- Function usage
- Multiple SQL statements
- Dangerous SQL operations
- Query result limits
- Read-only execution
- Type conversions
- Allowed SQL functions
- Unqualified dataset table references only

Unsafe SQL is rejected before reaching DuckDB.

This creates a security boundary between the LLM and the database.

DuckDB is also configured as a second line of defense: external
file/network access and temporary-disk spilling are disabled, while memory,
thread, result-size, and query-time limits constrain execution resources.

---

### 🧮 Robust Numeric and Data Handling

Real-world CSV datasets frequently contain numbers stored as strings rather than clean numeric values.

The Query Planner supports patterns such as:

```text
1,234,567.89
$1,234.50
25%
```

For example, numeric text can be safely converted using:

```sql
TRY_CAST(...)
```

Thousands separators can be removed using:

```sql
REPLACE(...)
```

Currency values can be cleaned before conversion:

```sql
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
```

The application deliberately avoids unsupported or unsafe SQL functions such as `REGEXP_REPLACE`.

---

### 📅 Conservative Date Preparation

Uploads retain their original values and dtypes for preview. Before planning,
`execution_preparation.py` creates a separate DataFrame copy and normalizes
only confidently detected calendar-date columns:

- ISO dates in `YYYY-MM-DD` format.
- US slash dates in `M/D/YYYY` or `MM/DD/YYYY` format, with at least one
  day greater than 12 to establish month/day ordering.
- Every non-null value must match the same format and parse successfully.

Bare years, ambiguous dates such as a column containing only `12/7/2023`
and `1/2/2022`, mixed formats, invalid dates and unsupported values remain
unchanged. Null positions are preserved. Existing datetime dtypes, including
timezones, are retained. CSV ingestion preserves text, including zero-padded IDs and literal `NA`/`NULL`
labels; empty cells are the explicit missing-value convention. Execution preparation
can normalize canonical, representable integer and decimal text separately, while
leaving zero-padded IDs, bare years, mixed values and precision-sensitive numbers
unchanged. Currency, percentages and booleans are not coerced during ingestion.

The prepared DataFrame is re-profiled. The Query Planner receives that
execution profile, and SQLExecutor receives the same prepared DataFrame.
The planner uses `pandas_dtype` as the physical type; semantic inference alone
does not mean a text column has become a datetime column.

For normalized datetime columns, predicates and date functions use the column
directly:

```sql
SELECT "First_Name", "Last_Name"
FROM "dataset"
WHERE "Join_Date" > DATE '2022-12-31'
```

The planner is instructed not to wrap normalized dates in `TRY_CAST` or
`TRY_STRPTIME`, and not to guess formats for ambiguous or mixed text dates.
Future safe coercions can extend this preparation layer. CSV loading, SQL
execution, validation and runtime protections retain their existing roles.

---

### 💰 Explicit Monetary Threshold Handling

The Query Planner includes deterministic handling for explicit monetary quantities.

Examples:

```text
$5 million
$10 million
$2.5 million
$750 thousand
$1 billion
$5M
$750K
```

These are converted to their mathematical equivalents:

```text
$5 million      → 5000000
$10 million     → 10000000
$2.5 million    → 2500000
$750 thousand   → 750000
$1 billion      → 1000000000
```

This is a narrow safeguard, not proof of semantic correctness. It only changes a single unambiguous monetary comparison. Unknown terms (including box office, budget and turnover), multiple quantities, and ambiguous expressions leave SQL unchanged. Always inspect important results.

---

## 🏗️ Architecture

The application follows a controlled pipeline that separates data processing, AI reasoning, security validation, SQL execution, and result presentation.

```text
                         User
                           │
                           ▼
                  ┌─────────────────┐
                  │  Streamlit UI   │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │   Data Loader   │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │  Data Profiler  │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │    AI Agent     │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ Prepare Typed   │
                  │ Copy + Profile  │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │  Query Planner  │
                  │      Groq       │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ SQL Security    │
                  │ Validator       │
                  │    SQLGlot      │
                  └────────┬────────┘
                           │
                     Valid SQL
                           │
                           ▼
                  ┌─────────────────┐
                  │  SQL Executor   │
                  │     DuckDB      │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ Query Results   │
                  └───────┬─────────┘
                          │
                 ┌────────┴────────┐
                 ▼                 ▼
        ┌─────────────────┐ ┌─────────────────┐
        │ Chart Generator │ │    Explainer    │
        └────────┬────────┘ └────────┬────────┘
                 │                   │
                 └─────────┬─────────┘
                           ▼
                    Results in UI
```

---

## 🔄 Request Flow

1. The user uploads a CSV dataset.
2. The Data Loader reads and prepares the dataset.
3. The Data Profiler analyzes the dataset structure and columns.
4. The user asks an analytical question in natural language. For a
   follow-up, the planner may also receive bounded context from prior
   successful turns in the same browser session.
5. The agent prepares a typed copy and re-profiles it; the Query Planner receives
   the question and execution profile.
6. Groq generates a DuckDB-compatible SQL query.
7. The generated SQL is treated as untrusted input.
8. SQLGlot parses and validates the SQL.
9. Security rules verify that the query is read-only and accesses only approved resources.
10. Unsafe or invalid SQL is rejected.
11. Valid SQL is passed to the SQL Executor.
12. DuckDB executes the analytical query against the prepared execution DataFrame.
13. The result is processed by the application.
14. The Chart Generator determines whether a visualization is useful.
15. The Explainer generates a concise analytical interpretation.
16. The Streamlit interface presents the result.

---

## 🔐 Security Model

The application follows a **defense-in-depth** approach.

The LLM prompt provides instructions, but the application does not rely on the LLM to enforce security.

```text
LLM Instructions
       │
       ▼
Query Planner
       │
       ▼
SQLGlot AST Validation
       │
       ├── Statement validation
       ├── Table validation
       ├── Function allowlist
       ├── Dangerous operation checks
       ├── Multiple statement checks
       └── Result limit enforcement
       │
       ▼
    Safe SQL
       │
       ▼
    DuckDB
```

The validator rejects operations such as:

```text
INSERT
UPDATE
DELETE
DROP
ALTER
CREATE
TRUNCATE
COPY
ATTACH
DETACH
INSTALL
LOAD
CALL
EXPORT
IMPORT
```

The application is designed specifically for read-only analytical workloads.

---

## 🧪 Example Analytical Queries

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

## 📈 Result Presentation

Depending on the analytical result, the application can present:

- Query results in a table
- Generated SQL
- Result metadata
- Visualizations when appropriate
- AI-generated analytical explanations
- Important values and patterns
- Rankings and comparisons
- Limitations of the result

The goal is to provide both the **answer** and enough information to understand how the answer was produced.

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

## 🧩 Project Structure

```text
ai-data-analyst-agent/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── agent.py
│   │   ├── chart_generator.py
│   │   ├── data_loader.py
│   │   ├── data_profiler.py
│   │   ├── execution_preparation.py
│   │   ├── numeric_preparation.py
│   │   ├── semantic_checks.py
│   │   ├── explainer.py
│   │   ├── llm_client.py
│   │   ├── query_planner.py
│   │   └── sql_executor.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py
│   │
│   ├── prompts/
│   │   ├── __init__.py
│   │   └── query_planner.py
│   │
│   ├── ui/
│   │   ├── analysis.py
│   │   └── styles.css
│   │
│   └── utils/
│       ├── __init__.py
│       ├── analysis_capacity.py
│       ├── logger.py
│       └── security.py
│
├── data/
│   └── sample/
│       └── .gitkeep
│
├── tests/
│   ├── .gitkeep
│   ├── test_agent.py
│   ├── test_analysis_capacity.py
│   ├── test_config.py
│   ├── test_chart_generator.py
│   ├── test_data_loader.py
│   ├── test_data_profiler.py
│   ├── test_execution_preparation.py
│   ├── test_review_regressions.py
│   ├── test_explainer.py
│   ├── test_llm_client.py
│   ├── test_query_planner.py
│   ├── test_schemas.py
│   ├── test_security.py
│   ├── test_sql_executor.py
│   └── test_ui_error_handling.py
│
├── .env.example
├── .gitignore
├── .streamlit/
│   └── config.toml
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── k8s/                      # Kubernetes manifests (Kustomize)
├── pytest.ini
├── requirements.txt
└── README.md
```

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| **Python** | Core application language |
| **Streamlit** | Web application interface |
| **Groq** | LLM inference and SQL generation |
| **GPT-OSS 20B (configurable)** | Initial Groq model |
| **DuckDB** | Local analytical SQL execution |
| **SQLGlot** | SQL parsing and security validation |
| **Pandas** | Dataset processing |
| **Pydantic** | Data validation and schemas |
| **Pytest** | Automated testing |
| **Docker / Kubernetes** | Containerized, hardened deployment |

---

## Sharing the source for review

Share this GitHub repository or download its source from GitHub's **Code →
Download ZIP** menu. That download contains the committed source rather than
the contents of your local working folder. No archive is generated by the app.

Avoid compressing the entire local project folder: `.gitignore` controls Git
tracking, not what Windows includes in an archive. Local `.env`, `.venv`,
`.streamlit/secrets.toml`, `.coverage`, caches, logs and temporary scripts must
stay out of shared files. Coverage databases can contain local filesystem
paths and become stale. Use a fresh `pytest -q` report to verify coverage;
the reported test count and percentage depend on the exact revision and run.

---

## 📦 Installation

### 1. Clone the repository

```bash
git clone https://github.com/Dark-Frost009/ai-data-analyst-agent.git
cd ai-data-analyst-agent
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
```

### 3. Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
pip install -r requirements.txt
```

---

## 🔑 Environment Configuration

The app uses Groq through the provider-independent `LLMClient` interface. No
AWS account, SDK, credential file, region or role is required.

For local development copy `.env.example` to `.env`, then enter your key
privately in that ignored file. Never paste credentials into chat or commit them.
Startup, CSV uploads and offline tests work without a key; analysis needs one.

```text
LLM_PROVIDER=groq
LLM_MODEL_ID=openai/gpt-oss-20b
GROQ_API_KEY=
APP_ENV=development
APP_ACCESS_PASSWORD=
```

`openai/gpt-oss-20b` was listed as a production model and in the free-plan
limits on September 7, 2026. The default is configurable, and availability
must be checked for your account before a live demo. The published free
limits at that check were 30 requests/minute, 1,000 requests/day, 8,000
tokens/minute and 200,000 tokens/day. Your console limits take precedence.
Sources: [models](https://console.groq.com/docs/models) and
[rate limits](https://console.groq.com/docs/rate-limits).

Free quotas are limited. A successful analysis normally makes two requests
(planning and explanation), with prompts and completion budgets consuming
quota. The adapter has no automatic retries, paid-provider fallback, tools,
or automatic model substitution. Quota exhaustion requires trying later.
For GPT-OSS it requests low reasoning effort and excludes reasoning from the
returned answer; completion budgets are 2,048 for planning and 1,024 for
explanations. Truncated completions fail safely. These choices have offline
contract tests, not a live model-accuracy claim.
[Groq SDK](https://github.com/groq/groq-python),
[reasoning options](https://console.groq.com/docs/reasoning).

Other settings and defaults are in `.env.example`: upload/result size,
query timeout, one concurrent analysis per process, DuckDB memory/thread
limits, and provider connect/read timeouts. Only `groq` is implemented;
other provider names fail explicitly.

## ▶️ Running locally

```powershell
python -m streamlit run app/main.py
```

Open [localhost:8501](http://localhost:8501). Local development can omit the
access password; shared deployments must set it.

## ☁️ Streamlit Community Cloud

Use this repository, branch `main`, entry point `app/main.py`, and Python
3.11. In the application's **Advanced settings → Secrets** (or its settings
for an existing app), enter top-level TOML values privately:

```toml
APP_ENV = "production"
APP_ACCESS_PASSWORD = "replace-with-your-private-demo-password"
GROQ_API_KEY = "replace-with-your-private-groq-key"
LLM_PROVIDER = "groq"
LLM_MODEL_ID = "openai/gpt-oss-20b"
MAX_CONCURRENT_ANALYSES = "1"
```

These are placeholders, not working credentials. Top-level secrets become
environment variables. Never commit `.streamlit/secrets.toml`. Restart the
app after changing settings. In production a missing password locks the
interface; retain this gate for the shared demo. It is a shared access code,
not individual accounts or tenant isolation.
[Streamlit secrets guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management),
[top-level environment variables](https://docs.streamlit.io/develop/concepts/connections/secrets-management).

After configuring privately, use the synthetic evaluation CSV under
`tests/fixtures/` to check real answers against the expected results. Model
access, actual response quality, latency and account quotas need this live
check; passing offline tests cannot establish them.

## 🐳 Running with Docker

```powershell
docker build -t ai-data-analyst-agent .
docker run --rm -p 8501:8501 --env-file .env ai-data-analyst-agent
```

Create your private `.env` first. For a shared container set
`APP_ENV=production` and `APP_ACCESS_PASSWORD`. Do not mount any cloud
credential directories. The image runs as a non-root user, excludes local
secrets/data, and checks `/_stcore/health`. Open
[localhost:8501](http://localhost:8501).

### Docker Compose

`docker-compose.yml` runs the same image with the hardening used in
Kubernetes: a read-only root filesystem, a size-capped `/tmp` for large
uploads, all Linux capabilities dropped and a 2 GB memory cap.

```powershell
docker compose up --build
```

---

## ☸️ Running on Kubernetes

The `k8s/` folder deploys the app with Kustomize:

| File | Purpose |
|---|---|
| `namespace.yaml` | `ai-data-analyst` namespace with the *restricted* Pod Security Standard enforced |
| `configmap.yaml` | Non-secret settings (mirrors `.env.example`) |
| `deployment.yaml` | Non-root, read-only pod; startup/readiness/liveness probes on `/_stcore/health`; CPU/memory/disk sizing; zero-downtime rolling updates |
| `service.yaml` | ClusterIP Service with client-IP session affinity |
| `hpa.yaml` | Autoscales 1–3 pods on CPU (needs metrics-server) |
| `networkpolicy.yaml` | Only port 8501 in; only DNS and HTTPS (Groq) out |
| `ingress.yaml` | *Optional* ingress-nginx route with sticky cookies, 110 MB uploads and websocket timeouts |

**Local quick start (minikube):**

```powershell
minikube start --cni=calico            # calico makes the NetworkPolicy take effect
minikube addons enable metrics-server  # for the HPA

# Either let the cluster pull the published image from GHCR (no build needed),
# or build locally under the same name and load it so nothing is pulled:
docker build -t ghcr.io/dark-frost009/ai-data-analyst-agent:1.1.0 .
minikube image load ghcr.io/dark-frost009/ai-data-analyst-agent:1.1.0   # kind: kind load docker-image ...

kubectl apply -f k8s/namespace.yaml
kubectl -n ai-data-analyst create secret generic ai-data-analyst-secrets `
  --from-literal=GROQ_API_KEY=<your-groq-key> `
  --from-literal=APP_ACCESS_PASSWORD=<a-strong-access-code>

kubectl apply -k k8s/
kubectl -n ai-data-analyst rollout status deployment/ai-data-analyst
kubectl -n ai-data-analyst port-forward svc/ai-data-analyst 8501:80
```

Then open [localhost:8501](http://localhost:8501). The Secret is created by
command so no credential is ever committed; the pod will not start until it
exists.

**Design notes**

- **Sticky sessions.** Streamlit keeps each user's uploaded data and results
  in one pod's memory, so the Service (and the optional Ingress) pin each
  client to a pod. Scaling down ends the sessions on the removed pod, so the
  HPA scales down slowly.
- **Per-pod limits.** The concurrency guard and `MAX_LLM_REQUESTS_PER_HOUR`
  are per process. Three replicas mean up to three simultaneous analyses and
  three times the hourly Groq budget; lower the budget if you raise
  `maxReplicas`.
- **Temporary storage.** Large uploads spill to `/tmp`, which is an
  `emptyDir` capped at 1.5 GiB because the root filesystem is read-only.
  Its contents disappear when the pod restarts, which matches the app's
  no-permanent-storage design.
- **Published image.** CI publishes the image to
  `ghcr.io/dark-frost009/ai-data-analyst-agent` (see below), and
  `k8s/kustomization.yaml` points at a release tag. To roll out a new
  release, push a `vX.Y.Z` tag and set `newTag` to `X.Y.Z`.

### Helm chart

`charts/ai-data-analyst-agent` packages the same Deployment, Service,
ConfigMap, HPA, NetworkPolicy and optional Ingress as the Kustomize base, with
the same defaults. Unlike the Kustomize base it does not create or hardcode a
namespace: it installs into whatever `--namespace` you give it.

```bash
kubectl create namespace ai-data-analyst
# Optional but recommended: enforce the "restricted" Pod Security Standard.
kubectl label namespace ai-data-analyst pod-security.kubernetes.io/enforce=restricted

kubectl -n ai-data-analyst create secret generic ai-data-analyst-secrets \
  --from-literal=GROQ_API_KEY=<your-groq-key> \
  --from-literal=APP_ACCESS_PASSWORD=<a-strong-access-code>

helm install analyst charts/ai-data-analyst-agent --namespace ai-data-analyst
kubectl -n ai-data-analyst port-forward svc/analyst-ai-data-analyst-agent 8501:80
```

The chart never holds credentials: it references an existing Secret
(`existingSecret.name`, default `ai-data-analyst-secrets`), and the pod will
not start until that Secret exists. Common overrides:

| Value | Default | Purpose |
|---|---|---|
| `image.repository` | `ghcr.io/dark-frost009/ai-data-analyst-agent` | Image to run |
| `image.tag` | chart `appVersion` (`1.1.0`) | Release or `sha-` tag; `image.digest` wins if set |
| `existingSecret.name` / `.keys` | `ai-data-analyst-secrets` | Secret and key names for `GROQ_API_KEY` and `APP_ACCESS_PASSWORD` |
| `config.*` | mirrors `.env.example` | Non-secret settings; changes roll the pods |
| `resources` | 500m / 1Gi request, 2Gi limit | Pod sizing |
| `autoscaling.enabled` | `true` (1–3 pods) | HPA; set `false` to use `replicaCount` |
| `networkPolicy.enabled` | `true` | Port 8501 in, DNS and HTTPS out; `networkPolicy.ingressFrom` narrows sources |
| `ingress.enabled` | `false` | ingress-nginx route with sticky cookies, 110 MB uploads and websocket timeouts |

See [`values.yaml`](charts/ai-data-analyst-agent/values.yaml) for the full
list. Example with an ingress and a fixed replica count:

```bash
helm upgrade --install analyst charts/ai-data-analyst-agent -n ai-data-analyst \
  --set autoscaling.enabled=false --set replicaCount=2 \
  --set ingress.enabled=true --set 'ingress.hosts[0].host=analyst.example.com' \
  --set 'ingress.hosts[0].paths[0].path=/' --set 'ingress.hosts[0].paths[0].pathType=Prefix'
```

The design notes above (sticky sessions, per-pod limits, temporary storage)
apply to the chart too. CI runs `helm lint --strict` and validates
`helm template` output with kubeconform for both the defaults and
`ci/all-features-values.yaml`, and checks that the chart's `appVersion`
matches `newTag` in `k8s/kustomization.yaml`: bump both together on a release.

### Published container image

After the tests, Docker health check and manifest validation pass, the
`publish-image` CI job builds the image for `linux/amd64` and `linux/arm64`,
pushes it to GHCR with the repository's `GITHUB_TOKEN`, and attaches a signed
build provenance attestation.

| Push | Tags published |
|---|---|
| `main` | `main`, `latest`, `sha-<short>` |
| Tag `v1.2.3` | `1.2.3`, `1.2`, `1`, `sha-<short>` |

```bash
docker pull ghcr.io/dark-frost009/ai-data-analyst-agent:latest
gh attestation verify oci://ghcr.io/dark-frost009/ai-data-analyst-agent:latest --owner Dark-Frost009
```

Pin a version or `sha-` tag in production rather than `latest`. A new GHCR
package starts private: make it public under the package's settings on
GitHub, or give the cluster an image pull secret.

---

## 🧪 Testing

The project includes automated tests covering the major application components.

Run the complete test suite:

```powershell
pytest -q
```

The suite measures coverage for `app/` and enforces a minimum total coverage
of **70%**. The exact result is reported by every test run.

The offline semantic fixtures are in `tests/fixtures/analysis.csv` and
`analysis_cases.json`. Their response SQL is handwritten; expected rows are
checked through the real planner, security validator and DuckDB executor.
They cover counting, aggregate ranking, monetary/year filters, string
literals and empty results. They do not measure Groq's question-to-SQL
accuracy. The UI tests stub the unsupported AppTest upload widget boundary
and remote model, while exercising CSV parsing, analysis buttons, results,
charts, all seven error branches, replacement and reset behavior.

The test suite covers:

- Agent behavior
- Chart generation
- Data loading
- Data profiling
- Conservative date preparation, source immutability and null preservation
- Execution-schema alignment and the employee-after-2022 regression
- Explanation generation
- LLM client behavior
- Query planning
- Pydantic schemas
- SQL security validation
- SQL execution
- Configuration validation
- Streamlit-safe error presentation
- Streamlit startup smoke rendering
- Analysis-capacity control
- DuckDB timeout, interruption, and disk-spill protection
- Session-local follow-up context and reset behavior
- Offline end-to-end evaluation scenarios

Security tests specifically verify that unsafe SQL operations are rejected.

Run the application manually after changes that affect the interface:

```powershell
streamlit run app/main.py
```

Useful manual checks include replacing an uploaded CSV with another file of
the same name, clearing the active dataset, an unavailable Groq service,
and a query that reaches the configured result limit.

GitHub Actions runs automatically on every push and pull request. It executes
the test suite with the coverage floor, builds the Docker image, starts the
container, and waits for Docker to report it as healthy. Pushes to `main` and
version tags then publish the image to GHCR.

---

## 🚢 Deployment Checklist

See [OPERATIONS.md](OPERATIONS.md) for production defaults, quota controls,
health monitoring, crash cleanup, smoke tests and rollback instructions.

- Keep `APP_ENV=production` and a strong private `APP_ACCESS_PASSWORD`.
- Set `GROQ_API_KEY` privately and verify the model in your account.
- Run `pytest -q` on Python 3.11 and review the live synthetic-data answers.
- Check resource limits and quota before sharing the demo.
- For Docker hosting, build and verify the container health endpoint.
- Use only data you are authorized to send to the hosting service and Groq.

No deployment or account changes are performed by the offline test suite.

---

## 🧱 Design Principles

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

---

## 🔒 Data & Credential Safety

The CSV is processed in the app host's memory with pandas and restricted
DuckDB. It is not uploaded as a file to Groq, but **data values do leave the
host when you analyze**:

- Planning sends your question, the execution profile (exact column names,
  types, counts, numeric statistics and up to five sample rows with bounded
  sample text), and
  up to three previous successful questions and SQL statements.
- Explanation sends the validated SQL, result metadata and up to 20 result
  rows with bounded sample text. Values can contain personal or confidential information.
- Follow-up context stays in the browser's server session until cleared or
  lost, and is sent again with follow-up planning requests.

Because dataset values are embedded directly in both prompts, a cell
could in principle contain text written to look like an instruction to
the model (a prompt-injection attempt). Both prompts explicitly instruct
the model to treat all such values as data, never as instructions, but
this is a prompt-level mitigation, not a code-enforced one — the model
could still be misled into producing a misleading explanation. This does
not affect SQL safety: the security validator and DuckDB execution
boundary are independent of prompt content and are not weakened by it.

Use synthetic or non-sensitive data for the demo. No automatic redaction
or provider data-retention guarantee is implemented. Review the provider's
[Your Data documentation](https://console.groq.com/docs/your-data) for your
account before uploading sensitive material. Server logs may include SQL,
filenames, normalized headers and execution diagnostics; protect log access.
The adapter does not log API keys or raw provider response bodies.

`.env`, `.streamlit/secrets.toml`, environments and local uploaded data are
ignored by Git. The bundled fixture is deliberately synthetic. Never commit
real credentials or uploaded datasets.

---

## ⚠️ Current Limitations

The current version is primarily designed for structured CSV-based analytical workflows.

Current limitations include:

- Primarily focused on CSV datasets
- Query generation depends on LLM quality
- Complex analytical questions may require additional validation or refinement
- Dataset size is limited by the local execution environment
- A shared password gate is available; individual accounts and tenant isolation are not implemented
- UNION, INTERSECT and EXCEPT are intentionally unsupported
- Monetary correction is conservative and English-only: ambiguous predicates, multiple monetary quantities and unknown terms are left unchanged
- Follow-up context is session-only, limited to three successful turns, and
  is not durable query history
- The app is intended for controlled, trusted CSV uploads rather than
  arbitrary public file-processing workloads

---

## 🗺️ Future Roadmap

Potential future improvements include:

```text
Current
   │
   ├── CSV Upload
   ├── Dataset Profiling
   ├── Natural-Language Questions
   ├── AI SQL Generation
   ├── SQL Security Validation
   ├── DuckDB Execution
   ├── Visualization
   └── AI Explanation
          │
          ▼
Future
   │
   ├── Durable Query History
   ├── Multiple Dataset Support
   ├── Advanced Visualizations
   ├── Query History
   ├── Result Caching
   ├── Authentication
   └── Production Monitoring
```

---

## 💡 Why This Project?

This project demonstrates how generative AI can be integrated into a data-analysis workflow without giving the language model direct control over database execution.

The architecture combines:

- Generative AI
- Natural-language processing
- SQL generation
- Data engineering
- Data analysis
- Application security
- Automated testing
- Cloud AI services

The key architectural principle is the separation between **AI-generated SQL** and **SQL execution**.

Instead of allowing the LLM to directly interact with the database:

```text
Natural Language
      ↓
     LLM
      ↓
Generated SQL
      ↓
Security Validation
      ↓
    DuckDB
      ↓
   Results
```

This provides an additional security boundary and makes the system easier to reason about, test, and extend.

---

## 👨‍💻 Author

**Sayantan Chaklader**

AI/ML • Data Analytics • Python

GitHub:  
https://github.com/Dark-Frost009

---

## 📌 Project Status

**Deployed on Streamlit Community Cloud with Groq and a shared password gate.**

- Live app: [groq-data-analyst.streamlit.app](https://groq-data-analyst.streamlit.app/).
- Local validation (October 2, 2026): **468 tests passed** on Python 3.12.7 with the patched dependencies and production safeguards, with **89.12% coverage** in the actual repository. Detailed release checks are recorded in OPERATIONS.md. The earlier review-fix batch passed 436 tests with 89.55% coverage. The previous typed-execution release passed 387 tests with 88.97% coverage.
- [GitHub Actions validation](https://github.com/Dark-Frost009/ai-data-analyst-agent/actions/runs/36924788796) passed Python 3.11 tests and Docker build/startup health checks for the typed-execution fix, commit `fb16dba`.
- Local execution against `Messy_Employee_dataset.csv` returned 445 rows for employees joining after 2022; the user confirmed the deployed date fix works. The latest release includes project-review fixes, large-file support and production operation safeguards; see the release verification record for hosted status.
- A manual live check using the bundled synthetic CSV returned the expected artists **A and C** for “Which artists in year 2015 had gross over $5 million?” The public password gate was also checked independently.

This is a deployment smoke check, not a comprehensive model-accuracy evaluation.
Offline fixtures use fixed model responses and validate the surrounding pipeline.
Run `pytest -q` for current local results. Remaining work includes individual
user accounts, durable query history and production monitoring.


### Production operations

AI requests are capped at 60 per hour per process (`MAX_LLM_REQUESTS_PER_HOUR`),
including planning and explanation attempts. Provider quotas can be stricter.
Failed provider calls are not retried automatically, and credential/access/quota
failures have fixed user-facing messages. Logs include safe status, timings and
reported token counts without private request contents. Docker defaults to
production and requires an access code. GitHub checks dependencies against OSV;
existing Dependabot updates remain enabled. A separate workflow probes the
hosted server every 30 minutes without credentials or AI calls.
