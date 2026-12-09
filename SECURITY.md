# Security policy

## Supported versions

Only the latest release receives fixes. Check [Releases](https://github.com/Dark-Frost009/ai-data-analyst-agent/releases)
for the current version.

| Version | Supported |
|---|---|
| Latest release (`1.2.x`) | Yes |
| Older releases | No |

## Reporting a vulnerability

Please do **not** open a public issue for a security problem.

Report it privately through GitHub instead: open the repository's
**Security** tab and click **Report a vulnerability**
([direct link](https://github.com/Dark-Frost009/ai-data-analyst-agent/security/advisories/new)).

Include what you found, how to reproduce it, and what an attacker could do
with it. You should get a first reply within a week. Please give a reasonable
amount of time for a fix before disclosing it publicly.

## Scope

In scope:

- Bypasses of the SQL security validator (SQL that should be rejected but
  runs, or reads or writes outside the uploaded dataset).
- Bypasses of the shared access-code gate.
- Leaks of credentials (`GROQ_API_KEY`, `APP_ACCESS_PASSWORD`) through the
  app, logs, the container image or the Kubernetes/Helm manifests.
- Resource-limit bypasses that let one upload or query exhaust the host.

Out of scope:

- The model writing a wrong or misleading explanation (prompt injection
  through dataset values is a known, documented limitation; see the README's
  *Data & Credential Safety* section) unless it also defeats the SQL validator.
- Quota exhaustion on the free public demo.
- Findings that need a stolen access code or Groq key.

Never send real credentials or private data in a report.
