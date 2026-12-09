# Changelog

All notable changes to this project are listed here. Versions follow
[Semantic Versioning](https://semver.org/). Each release is published as
`ghcr.io/dark-frost009/ai-data-analyst-agent:<version>`.

## [Unreleased]

### Added
- `SECURITY.md`, `CONTRIBUTING.md`, issue templates and a pull request
  template.
- CI runs the test suite on Python 3.11, 3.12 and 3.13 (the Docker image's
  version).

### Changed
- Docker image now runs on Python 3.13 (#21).
- Dependency updates (#22): duckdb 2.0.1, sqlglot 30.38.0, pydantic 2.14.4,
  plotly 7.2.0, python-dotenv 1.2.4, pytest 9.2.0.
- pandas 3.1.2 (#23). Dates are still parsed at nanosecond resolution and text
  columns stay `object`, so dataset profiles, planner prompts and the
  conservative date checks (for example a `9999-12-31` sentinel column stays
  text) behave exactly as on pandas 2.
- README: deployment architecture diagram (#19), refreshed layout (#18) and an
  up-to-date project structure (#20).
- CI runs on pull requests and on pushes to `main` and version tags only,
  cancels superseded pull request runs and sets job timeouts.
- Dependabot groups each ecosystem's updates into one pull request.
- The hosted health probe reports a sleeping Streamlit Community Cloud app
  as a warning instead of a failed run; server errors and timeouts still fail
  (#20).

## [1.2.0] - 2026-12-09

### Added
- Helm chart in `charts/ai-data-analyst-agent`, mirroring the `k8s/` Kustomize
  base, with a `helm-validate` CI job (#15). The chart version now moves in
  lockstep with the app version.

### Changed
- Docker image now runs on Python 3.12 (#16).
- Replaced the deprecated `use_container_width=True` with `width="stretch"`
  across the Streamlit UI (#14).
- Dependency updates: duckdb, pydantic, plotly (#16), pytest 9.1.1 (#2),
  python-dotenv 1.2.3 (#3).

## [1.1.0] - 2026-12-09

### Added
- CI publishes the Docker image to GHCR on `main` and version tags (#13).
- Kubernetes manifests (Kustomize base), `docker-compose.yml` and a
  `k8s-validate` CI job (#11).
- Shared access-code gate for the public demo (`APP_ACCESS_PASSWORD`);
  production fails closed without it.
- Large CSVs are analyzed from temporary disk storage with bounded memory,
  row, disk and time limits.
- Conservative typed date preparation with conversion-fidelity checks.
- Demo GIF and screenshots in the README (#8), Dependabot configuration and a
  scheduled health probe for the hosted demo.

### Changed
- The LLM adapter now uses Groq (default model `openai/gpt-oss-20b`) instead
  of Amazon Bedrock.
- Streamlit 1.68.0, clearing the pillow security advisories (#12).

## [1.0.0] - 2026-09-04

First public release: Streamlit app with Amazon Bedrock SQL planning, SQLGlot
security validation, read-only DuckDB execution, session-local follow-up
questions, a hardened Docker image and CI.

[Unreleased]: https://github.com/Dark-Frost009/ai-data-analyst-agent/compare/v1.2.0...HEAD
[1.2.0]: https://github.com/Dark-Frost009/ai-data-analyst-agent/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/Dark-Frost009/ai-data-analyst-agent/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/Dark-Frost009/ai-data-analyst-agent/releases/tag/v1.0.0
