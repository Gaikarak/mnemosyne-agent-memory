# 3-Tier Memory Engine

[![CI](https://github.com/Gaikarak/mnemosyne-agent-memory/actions/workflows/ci.yml/badge.svg)](https://github.com/Gaikarak/mnemosyne-agent-memory/actions/workflows/ci.yml)

> **Part of [concord-agent-platform](https://github.com/Gaikarak/concord-agent-platform)**: this component is composed with eight others into one durable, approval-gated agent platform ([live demo](https://concord-agent-platform.onrender.com)).

Scratchpad → compressed episodic summaries → semantic vector recall, with automated TTL + decay eviction. Thesis: more context is more cost and more confusion, not more intelligence.

## Architecture

```mermaid
flowchart TB
  T[new turn] --> SP["Tier 1: Scratchpad<br/>hard token budget, verbatim"]
  SP -- overflow --> D[demoted turns]
  D -- "every N" --> EP["Tier 2: Episodic<br/>lossy summaries, TTL 1 day"]
  F[durable fact] --> SEM["Tier 3: Semantic<br/>vectors, TTL 30 days"]
  Q[query] --> R{recall top-k}
  EP --> R
  SEM --> R
  R --> CTX[prompt context = recalled memory + scratchpad]
  SW["sweep(): retention = importance × 0.5^(age/half-life) + 0.1·ln(1+hits)<br/>evict if below floor or past TTL"] -.-> EP
  SW -.-> SEM
```

## What is verified (5 tests, all pass)
* Scratchpad stays within budget (± one turn) and overflow becomes episodes.
* A planted fact is recalled top-1 among 200 distractors.
* Decay/TTL: trivia is forgotten, important and *recently recalled* items survive, hard TTL beats everything.
* Save/load round-trip.
* **Measured (synthetic)**: 300 chatter turns + 1 planted fact → naive full history **6,890 tokens**, tiered prompt **198 tokens (−97.1%)**, planted fact still present.

## Teardown

**What broke / what I learned**
* My first decay test failed: with half-life 100s, a 0.95-importance fact fell below the eviction floor after 4 half-lives. The engine was right and my expectation was wrong, but it exposed a real design question: *should important things ever decay?* Here, yes unless they're recalled; recall resets the clock and adds a hit bonus. Pinning is the obvious next feature.
* Compression is deliberately lossy. The default summariser keeps the first sentence of each turn. Details inside demoted turns are gone unless promoted with `remember()`.

**Costs**: token counts use a ~4 chars/token estimate (not billing-accurate), and the 97% figure is from a synthetic workload full of low-value chatter. Real savings depend on your traffic; measure on your own transcripts.

**Scope**: a dependency-free hashing embedder and an extractive summariser sit behind small interfaces (`embed()`, `summariser`), so a real embedding model or LLM summariser drops in without touching the engine. Brute-force cosine search suits up to ~10^5 items.

## Run
```
pip install -r requirements.txt && python -m pytest -q -s
```

## Evidence

- CI runs on every push and pull request on Python 3.11 and 3.12 (lint, format check, tests); the full test log is attached to each run. Status: the badge at the top of this page.
- [Recorded local run](docs/proof/test-run.txt) with the environment header: 5 passed in 0.66s.

<a href="https://github.com/Gaikarak"><img src="https://raw.githubusercontent.com/Gaikarak/relapse/main/docs/images/signature.svg" alt="Designed and developed by Ak" width="260"></a>
