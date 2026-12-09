# Changelog

All notable changes to this project are listed here. Versions follow
[Semantic Versioning](https://semver.org/). Each release is published as
`ghcr.io/dark-frost009/ai-data-analyst-agent:<version>`.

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

### Changed
- Streamlit 1.68.0, clearing the pillow security advisories (#12).

[1.2.0]: https://github.com/Dark-Frost009/ai-data-analyst-agent/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/Dark-Frost009/ai-data-analyst-agent/compare/v1.0.0...v1.1.0
