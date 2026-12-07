# Changelog — reel-idea-engine

All notable changes to this project are documented here. Dates are in
UTC as recorded in the commit history on `main`.

## [0.1.0] — 2026-12-07

First release.

### Added

- Rule-based reel ideas from trend mechanics: `make_ideas` takes the
  mechanic of each trend — the shape, not the subject — and makes
  exactly 5 unique ideas; `pick_best` picks the best one. No LLM, no
  API key. Every twist changes the meaning, the ending, or the
  presentation.
- CLI `reel-idea-engine`.
- Example `examples/trends.json`.
- Tests: `tests/test_ideas.py`.
- GitHub Actions CI workflow running the tests.
- Documentation: README, CONTRIBUTING, CODE_OF_CONDUCT,
  GOOD_FIRST_ISSUES, bug-report and feature-request issue templates,
  MIT LICENSE.
