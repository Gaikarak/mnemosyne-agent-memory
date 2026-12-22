# Changelog

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0]

- Three-tier memory engine: scratchpad, episodic summaries and semantic recall, with TTL and decay eviction.
- CI on Python 3.11 and 3.12 with ruff; recorded test run in `docs/proof/`.
- Save and load no longer leave file handles open.
- 5 tests in CI. Dependabot, CodeQL, security policy, contributing guide, templates and pre-commit added.
