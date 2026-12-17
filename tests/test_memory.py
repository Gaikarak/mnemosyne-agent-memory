import random
from memory.engine import MemoryEngine
from memory.embed import tokens


class Clock:
    t = 0.0
    def __call__(self): return self.t


def test_scratchpad_is_bounded_and_overflow_becomes_episodes():
    m = MemoryEngine(scratch_budget=60, episode_every=3)
    for i in range(40):
        m.observe(f"Turn {i}: the user talked about topic number {i}. More filler words here.")
    assert sum(tokens(t) for t in m.scratch) <= 60 + 25   # at most one turn over, never unbounded
    assert any(it.kind == "episode" for it in m.items.values())
    assert len(m.scratch) < 10


def test_semantic_recall_finds_planted_fact_among_distractors():
    m = MemoryEngine()
    m.remember("The production database password rotation happens every ninety days via Vault", 0.9)
    rng = random.Random(1)
    words = "apple river engine paper window garden cloud pencil mirror candle bridge ocean".split()
    for _ in range(200):
        m.remember(" ".join(rng.choices(words, k=8)), 0.5)
    top = m.recall("how often does the database password rotate in Vault?", k=3)
    assert "Vault" in top[0].text


def test_ttl_and_decay_forget_unimportant_but_keep_important_and_recalled():
    c = Clock(); m = MemoryEngine(clock=c, half_life=100, floor=0.08)
    keep = m.remember("customer prefers metric units", 0.95)
    trivia = m.remember("the weather was cloudy during lunch", 0.2)
    used = m.remember("deploy window is tuesday mornings", 0.35)
    c.t = 150
    m.recall("when is the deploy window tuesday")        # a hit extends life
    c.t = 250
    dead = set(m.sweep())
    assert trivia in dead and keep not in dead and used not in dead
    c.t = 10**9                                           # hard TTL beats everything
    assert set(m.sweep()) >= {keep, used}


def test_context_cost_vs_naive_full_history():
    """The point of the engine: bounded prompt size as history grows, key fact still present."""
    m, full = MemoryEngine(scratch_budget=200), []
    m.remember("Customer ACME requires SOC2 report before signing", 0.9)
    for i in range(300):
        t = f"Turn {i}: discussed item {i} with several words of routine chatter about nothing important."
        m.observe(t); full.append(t)
    ctx = m.build_context("what does ACME require before signing?")
    naive = sum(tokens(t) for t in full)
    ours = tokens(ctx)
    print(f"naive={naive} tokens, tiered={ours} tokens, reduction={1 - ours / naive:.1%}")
    assert "SOC2" in ctx and ours < naive * 0.1


def test_persistence_roundtrip(tmp_path):
    m = MemoryEngine(); m.remember("alpha beta gamma", 0.9); m.observe("hello there")
    p = str(tmp_path / "m.json"); m.save(p)
    m2 = MemoryEngine.load(p)
    assert m2.scratch == ["hello there"] and m2.recall("alpha beta")[0].text == "alpha beta gamma"
