# Changelog

## [0.3.1] - 2027-01-01

### Fixed
- `no-concurrency` no longer fires on release/deploy workflows (cancel-in-progress is dangerous for releases)
- `no-path-filter` no longer fires on tag-triggered or release workflows
- `serial-jobs` no longer fires on release/deploy pipelines (build → publish order is intentional)

### Added
- `matrix-no-fail-fast` (medium): large matrix with `fail-fast: false` wastes minutes
- `continue-on-error` (low): silently ignored step failures

## [0.3.0] - 2026-12-31

### Added
- Workflow classification: test, release, deploy, lint, docs — each gets tailored suggestions
- Context-aware permissions: release workflows get `contents: write`, deploy gets `pages: write`
- `release-unpinned-publisher` (critical): release actions with secrets on mutable refs
- `release-no-environment` (high): release workflows without environment protection
- `secrets-to-mutable-action` (high): secrets passed to tag-pinned third-party actions
- `broad-permissions` (high/medium): `write-all` or 4+ write scopes

### Changed
- Concurrency message improved to explain the "3 pushes = 3 CI runs" scenario
- Permissions suggestion now explains GITHUB_TOKEN default access

## [0.2.0] - 2026-12-30

### Added
- `dangerous-checkout` (critical): `pull_request_target` with PR head checkout
- `expression-injection` (critical): untrusted input in `run:` blocks
- `tag-pinned-action` (medium): third-party actions pinned to tags instead of SHAs
- `deprecated-commands` (medium): `::set-output`/`::save-state`
- `expensive-macos-runner` (medium): macOS runner for non-macOS work
- Critical severity level and exit code 2

### Removed
- `full-git-clone` rule (fetch-depth: 1 is the default for actions/checkout)

## [0.1.0] - 2026-12-21

### Added
- Initial release with 14 rules
- CLI with `--json` output
- GitHub Action (`shiftline-tw/ci-optimizer@v1`)
- Pre-commit hook support
- Remote repo analysis (`analyze-repo.sh`)
