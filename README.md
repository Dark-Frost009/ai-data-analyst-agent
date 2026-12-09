# 🤖 AI Data Analyst Agent

[![CI](https://github.com/Dark-Frost009/ai-data-analyst-agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Dark-Frost009/ai-data-analyst-agent/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Dark-Frost009/ai-data-analyst-agent)](https://github.com/Dark-Frost009/ai-data-analyst-agent/releases/latest)
[![Live demo](https://img.shields.io/badge/live%20demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://groq-data-analyst.streamlit.app/)
[![Image](https://img.shields.io/badge/image-ghcr.io-2496ED?logo=docker&logoColor=white)](https://github.com/Dark-Frost009/ai-data-analyst-agent/pkgs/container/ai-data-analyst-agent)

Upload a CSV, ask a question in plain English, and get an answer with a table,
a chart and a short explanation.

Under the hood, Groq turns the question into DuckDB SQL, an independent
SQLGlot security layer validates that SQL, and DuckDB runs it read-only
against your data.

**[Open the live demo →](https://groq-data-analyst.streamlit.app/)** The demo
is protected by a shared access code (it guards the free AI quota); ask the
author for access. The free host sleeps when idle, so the first visit may take
a moment to wake up.

**Contents:** [Preview](#-preview) · [Quick start](#-quick-start) ·
[Features](#-features) · [Architecture](#️-architecture) ·
[Configuration](#-configuration) · [Deployment](#-deployment) ·
[Releases](#-releases) · [Testing](#-testing) · [Security & data](#-data--credential-safety)

---

## 🎬 Preview

A real run on the live app: upload a messy employee CSV, ask *"How many employees joined after 2022?"* in plain English, and get an AI-written insight, the result table and the SQL that produced it.

<p align="center">
  <img src="docs/images/demo.gif" alt="Demo: uploading a CSV, asking a question in plain English, and getting an insight, a result table and the generated SQL" width="100%">
</p>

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

## ⚡ Quick start

You need a free [Groq API key](https://console.groq.com/keys). The app starts
and accepts uploads without one, but analysis needs it.

**Option A: run the prebuilt image (no Python, no build).**

```bash
docker run --rm -p 8501:8501 \
  -e GROQ_API_KEY=<your-groq-key> \
  -e APP_ACCESS_PASSWORD=<pick-an-access-code> \
  ghcr.io/dark-frost009/ai-data-analyst-agent:1.2.0
```

Open [localhost:8501](http://localhost:8501) and enter the access code you
picked. The image defaults to production mode, so it refuses to unlock
without `APP_ACCESS_PASSWORD`.

**Option B: run from source (Python 3.11, 3.12 or 3.13).**

```powershell
git clone https://github.com/Dark-Frost009/ai-data-analyst-agent.git
cd ai-data-analyst-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1      # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env            # macOS/Linux: cp .env.example .env
# put your GROQ_API_KEY in .env
python -m streamlit run app/main.py
```

Local development (`APP_ENV=development`) can omit the access password.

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

### Application pipeline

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

### Deployment architecture

The app above is packaged once as a container image and that same image runs
everywhere. Secrets (`GROQ_API_KEY`, `APP_ACCESS_PASSWORD`) are never baked
into the image; each platform injects them at runtime.

```mermaid
flowchart LR
    dev["Push to main<br/>or tag vX.Y.Z"] --> ci["GitHub Actions CI<br/>tests · OSV check · Docker health<br/>Kustomize + Helm validation"]
    ci --> ghcr[("GHCR image<br/>ghcr.io/dark-frost009/ai-data-analyst-agent")]
    ghcr --> docker["Docker / Compose<br/>local or single host"]
    ghcr --> k8s["Kubernetes<br/>k8s/ Kustomize or Helm chart"]
    dev -. "main branch" .-> cloud["Streamlit Community Cloud<br/>live demo (builds from source)"]
    secrets["Secrets at runtime<br/>.env · K8s Secret · Cloud Secrets"] -.-> docker
    secrets -.-> k8s
    secrets -.-> cloud
```

| Target | How it runs | Where secrets come from |
|---|---|---|
| Docker / Compose | Prebuilt GHCR image or a local build | `.env` file |
| Kubernetes | Same image via `k8s/` (Kustomize) or `charts/` (Helm), 1–3 hardened pods | Kubernetes Secret created by command |
| Streamlit Community Cloud | Builds `app/main.py` from `main` | App **Settings → Secrets** |

See [Deployment](#-deployment) for the commands.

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

## 📚 Technical details

Deeper write-ups live in [docs/technical-details.md](docs/technical-details.md):

- [Example analytical queries](docs/technical-details.md#example-analytical-queries) with the SQL the planner generates.
- [Correctness and hosting limits](docs/technical-details.md#correctness-and-hosting-limits): upload, row and memory ceilings, conversion checks, chart rules and large-file handling.
- [Design principles](docs/technical-details.md#design-principles) behind the pipeline.

---

## 🧩 Project Structure

```text
ai-data-analyst-agent/
│
├── app/
│   ├── main.py                    # Streamlit entry point
│   ├── config.py
│   ├── core/
│   │   ├── agent.py
│   │   ├── chart_generator.py
│   │   ├── data_loader.py
│   │   ├── data_profiler.py
│   │   ├── disk_dataset.py
│   │   ├── execution_preparation.py
│   │   ├── explainer.py
│   │   ├── llm_client.py
│   │   ├── numeric_preparation.py
│   │   ├── query_planner.py
│   │   ├── semantic_checks.py
│   │   └── sql_executor.py
│   ├── models/
│   │   └── schemas.py
│   ├── prompts/
│   │   └── query_planner.py
│   ├── ui/
│   │   ├── analysis.py
│   │   └── styles.css
│   └── utils/
│       ├── analysis_capacity.py
│       ├── dataset_resources.py
│       ├── logger.py
│       ├── pandas_compat.py       # keeps pandas 3 output identical to pandas 2
│       ├── prompt_budget.py
│       ├── request_budget.py
│       ├── security.py            # SQLGlot SQL validator
│       └── temporary_storage.py
│
├── tests/                         # 23 test modules
│   └── fixtures/                  # synthetic CSV + offline evaluation cases
│
├── charts/ai-data-analyst-agent/  # Helm chart
├── k8s/                           # Kubernetes manifests (Kustomize)
├── docs/                          # technical details, screenshots, demo GIF
├── scripts/                       # CI helpers: dependency advisory check, hosted health probe
├── data/sample/                   # placeholder; real datasets are never committed
├── .github/                       # CI, health probe, Dependabot, issue/PR templates
├── .streamlit/config.toml
├── .env.example
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── CHANGELOG.md
├── CONTRIBUTING.md
├── OPERATIONS.md
├── SECURITY.md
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
| **Docker / Kubernetes / Helm** | Containerized, hardened deployment |
| **GitHub Actions + GHCR** | CI and published container images |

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

## 🔑 Configuration

The app talks to Groq through the provider-independent `LLMClient` interface.
No cloud account, SDK, credential file, region or role is needed.

Copy `.env.example` to `.env` and fill in your values privately in that
ignored file. Never paste credentials into chat or commit them.

```text
LLM_PROVIDER=groq
LLM_MODEL_ID=openai/gpt-oss-20b
GROQ_API_KEY=
APP_ENV=development
APP_ACCESS_PASSWORD=
```

`openai/gpt-oss-20b` is the configurable default; check that your Groq account
can use it ([models](https://console.groq.com/docs/models),
[rate limits](https://console.groq.com/docs/rate-limits)). A successful
analysis normally makes two requests (planning and explanation). There are no
automatic retries, fallbacks or model substitutions, so an exhausted free quota
means trying again later. For GPT-OSS the adapter requests low reasoning effort,
with completion budgets of 2,048 tokens for planning and 1,024 for explanations;
truncated completions fail safely.

Every other setting (upload and result size, query timeout, concurrency,
DuckDB memory and threads, provider timeouts, hourly AI request cap) is
documented in `.env.example`. Only `groq` is implemented as a provider.

---

## 🚀 Deployment

Every option below runs the same hardened image: non-root user, health check
on `/_stcore/health`, and no secrets baked in. For a shared deployment always
set `APP_ENV=production` and a strong `APP_ACCESS_PASSWORD`.

### Published container image

CI builds the image for `linux/amd64` and `linux/arm64`, pushes it to the
public GHCR package
[`ghcr.io/dark-frost009/ai-data-analyst-agent`](https://github.com/Dark-Frost009/ai-data-analyst-agent/pkgs/container/ai-data-analyst-agent)
once tests, the Docker health check and manifest validation pass, and attaches
a signed build-provenance attestation.

| Push | Tags published |
|---|---|
| `main` | `main`, `latest`, `sha-<short>` |
| Tag `v1.2.3` | `1.2.3`, `1.2`, `1`, `sha-<short>` |

```bash
docker pull ghcr.io/dark-frost009/ai-data-analyst-agent:1.2.0
gh attestation verify oci://ghcr.io/dark-frost009/ai-data-analyst-agent:1.2.0 --owner Dark-Frost009
```

Pin a version or `sha-` tag in production rather than `latest`.

### Docker

```powershell
docker run --rm -p 8501:8501 --env-file .env ghcr.io/dark-frost009/ai-data-analyst-agent:1.2.0
# or build it yourself:
docker build -t ai-data-analyst-agent .
docker run --rm -p 8501:8501 --env-file .env ai-data-analyst-agent
```

Do not mount any cloud credential directories into the container.

### Docker Compose

`docker-compose.yml` builds the image and runs it with the same hardening as
Kubernetes: read-only root filesystem, a size-capped `/tmp` for large uploads,
all Linux capabilities dropped, `no-new-privileges` and a 2 GB memory cap.

```powershell
copy .env.example .env    # fill in GROQ_API_KEY and APP_ACCESS_PASSWORD
docker compose up --build
```

Then open [localhost:8501](http://localhost:8501).

### Kubernetes (Kustomize)

The `k8s/` folder deploys the published image with `kubectl apply -k`:

| File | Purpose |
|---|---|
| `namespace.yaml` | `ai-data-analyst` namespace with the *restricted* Pod Security Standard enforced |
| `configmap.yaml` | Non-secret settings (mirrors `.env.example`) |
| `deployment.yaml` | Non-root, read-only pod; startup/readiness/liveness probes; CPU/memory/disk sizing; zero-downtime rolling updates |
| `service.yaml` | ClusterIP Service with client-IP session affinity |
| `hpa.yaml` | Autoscales 1–3 pods on CPU (needs metrics-server) |
| `networkpolicy.yaml` | Only port 8501 in; only DNS and HTTPS (Groq) out |
| `ingress.yaml` | *Optional* ingress-nginx route with sticky cookies, 110 MB uploads and websocket timeouts |

Local quick start with minikube (kind works too):

```powershell
minikube start --cni=calico            # calico makes the NetworkPolicy take effect
minikube addons enable metrics-server  # for the HPA

kubectl apply -f k8s/namespace.yaml
kubectl -n ai-data-analyst create secret generic ai-data-analyst-secrets `
  --from-literal=GROQ_API_KEY=<your-groq-key> `
  --from-literal=APP_ACCESS_PASSWORD=<a-strong-access-code>

kubectl apply -k k8s/
kubectl -n ai-data-analyst rollout status deployment/ai-data-analyst
kubectl -n ai-data-analyst port-forward svc/ai-data-analyst 8501:80
```

Then open [localhost:8501](http://localhost:8501). The cluster pulls the
public image from GHCR, so nothing needs to be built. To test a local build
instead, tag it `ghcr.io/dark-frost009/ai-data-analyst-agent:1.2.0` and load
it with `minikube image load` (or `kind load docker-image`). The Secret is
created by command so no credential is ever committed; the pod will not start
until it exists.

### Helm

`charts/ai-data-analyst-agent` packages the same resources with the same
defaults. Unlike the Kustomize base it does not create a namespace; it
installs into whatever `--namespace` you give it.

```bash
kubectl create namespace ai-data-analyst
kubectl label namespace ai-data-analyst pod-security.kubernetes.io/enforce=restricted  # recommended

kubectl -n ai-data-analyst create secret generic ai-data-analyst-secrets \
  --from-literal=GROQ_API_KEY=<your-groq-key> \
  --from-literal=APP_ACCESS_PASSWORD=<a-strong-access-code>

helm install analyst charts/ai-data-analyst-agent --namespace ai-data-analyst
kubectl -n ai-data-analyst port-forward svc/analyst-ai-data-analyst-agent 8501:80
```

The chart never holds credentials: it references an existing Secret. Common
overrides:

| Value | Default | Purpose |
|---|---|---|
| `image.repository` | `ghcr.io/dark-frost009/ai-data-analyst-agent` | Image to run |
| `image.tag` | chart `appVersion` (`1.2.0`) | Release or `sha-` tag; `image.digest` wins if set |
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

### Kubernetes design notes (Kustomize and Helm)

- **Sticky sessions.** Streamlit keeps each user's uploaded data and results
  in one pod's memory, so the Service (and the optional Ingress) pin each
  client to a pod. Scaling down ends the sessions on the removed pod, so the
  HPA scales down slowly.
- **Per-pod limits.** The concurrency guard and `MAX_LLM_REQUESTS_PER_HOUR`
  are per process. Three replicas mean up to three simultaneous analyses and
  three times the hourly Groq budget; lower the budget if you raise
  `maxReplicas`.
- **Temporary storage.** Large uploads spill to `/tmp`, an `emptyDir` capped
  at 1.5 GiB because the root filesystem is read-only. Its contents disappear
  when the pod restarts, matching the app's no-permanent-storage design.

### Streamlit Community Cloud

The live demo runs here. Use this repository, branch `main`, entry point
`app/main.py`. In the app's **Settings → Secrets**, enter top-level TOML
values privately:

```toml
APP_ENV = "production"
APP_ACCESS_PASSWORD = "replace-with-your-private-demo-password"
GROQ_API_KEY = "replace-with-your-private-groq-key"
LLM_PROVIDER = "groq"
LLM_MODEL_ID = "openai/gpt-oss-20b"
MAX_CONCURRENT_ANALYSES = "1"
```

These are placeholders. Top-level secrets become environment variables; never
commit `.streamlit/secrets.toml`, and restart the app after changing them. In
production a missing password locks the interface. It is a shared access code,
not individual accounts. See the
[Streamlit secrets guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management).
After configuring, check real answers with the synthetic CSV under
`tests/fixtures/`; offline tests cannot prove model access, quality or quota.

---

## 📦 Releases

Releases follow [Semantic Versioning](https://semver.org/) and are listed in
[CHANGELOG.md](CHANGELOG.md). The current release is **v1.2.0**. The Helm
chart `version`, its `appVersion` and the image tag move in lockstep.

To cut a release `X.Y.Z`:

1. In one pull request, set `version` and `appVersion` in
   `charts/ai-data-analyst-agent/Chart.yaml` and `newTag` in
   `k8s/kustomization.yaml` to `X.Y.Z`, and add a `CHANGELOG.md` entry.
   CI fails if `appVersion` and `newTag` disagree.
2. Merge it once CI is green.
3. Create the tag `vX.Y.Z` on `main` (for example with **Releases → Draft a
   new release** on GitHub). CI then publishes `:X.Y.Z`, `:X.Y` and `:X`.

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

GitHub Actions runs on every pull request and on pushes to `main` and
version tags. It runs the test suite with the coverage floor on Python 3.11,
3.12 and 3.13, builds the Docker image, starts the container and waits for Docker
to report it as healthy, and validates the Kustomize, Compose and Helm files.
Pushes to `main` and version tags then publish the image to GHCR.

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
   ├── Multiple Dataset Support
   ├── Advanced Visualizations
   ├── Durable Query History
   ├── Result Caching
   ├── Individual User Accounts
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
- Containerized cloud deployment

The key architectural principle is the separation between **AI-generated SQL**
and **SQL execution**: the model only proposes SQL, and an independent
validator decides whether DuckDB may run it. That boundary makes the system
easier to reason about, test and extend.

---

## 🤝 Contributing and security

Issues and pull requests are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).
Please report security problems privately as described in
[SECURITY.md](SECURITY.md), not in a public issue.

---

## 👨‍💻 Author

**Sayantan Chaklader**

AI/ML • Data Analytics • Python

GitHub:  
https://github.com/Dark-Frost009

---

## 📌 Project Status

**v1.2.0, deployed on Streamlit Community Cloud with Groq and a shared access
code.**

- Live app: [groq-data-analyst.streamlit.app](https://groq-data-analyst.streamlit.app/)
  (access code on request).
- Container image on GHCR, plus Docker Compose, Kustomize and Helm deployment
  options, all validated in CI.
- CI runs the test suite with a 70% coverage floor, an OSV dependency check,
  a Docker build and health check, Kustomize and Helm validation, and image
  publishing. A separate workflow probes the hosted app every 30 minutes
  without credentials or AI calls (a sleeping app is reported as a warning). Run `pytest -q` for current local results.
- A manual live check with the bundled synthetic CSV returned the expected
  answer, and the password gate was checked independently. This is a smoke
  check, not a model-accuracy evaluation: offline fixtures use fixed model
  responses and validate the surrounding pipeline.

Remaining work includes individual user accounts, durable query history and
production monitoring. See [OPERATIONS.md](OPERATIONS.md) for production
defaults, quota controls, health monitoring, smoke tests and rollback.

### Production operations

AI requests are capped at 60 per hour per process (`MAX_LLM_REQUESTS_PER_HOUR`),
including planning and explanation attempts. Provider quotas can be stricter.
Failed provider calls are not retried automatically, and credential, access and
quota failures have fixed user-facing messages. Logs include safe status,
timings and reported token counts without private request contents. The Docker
image defaults to production and requires an access code. Dependabot updates
remain enabled.
