import pytest

from lrucache import LRUCache


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


def test_eviction_is_least_recently_used():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")            # a is now the most recent
    cache.put("c", 3)
    assert cache.get("a") == 1
    assert cache.get("b") is None
    assert cache.get("c") == 3
    assert cache.evictions == 1


def test_updating_a_key_does_not_evict():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)
    assert len(cache) == 2 and cache.evictions == 0
    assert cache.get("a") == 10


def test_ttl_expiry():
    clock = FakeClock()
    cache = LRUCache(4, ttl=10, clock=clock)
    cache.put("k", "v")
    clock.advance(9)
    assert cache.get("k") == "v"
    clock.advance(2)
    assert cache.get("k") is None
    assert cache.expirations == 1
    assert len(cache) == 0


def test_ttl_is_per_entry_not_global():
    clock = FakeClock()
    cache = LRUCache(4, ttl=10, clock=clock)
    cache.put("old", 1)
    clock.advance(8)
    cache.put("new", 2)
    clock.advance(3)
    assert cache.get("old") is None
    assert cache.get("new") == 2


def test_stats_count_hits_and_misses():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.get("a")
    cache.get("missing")
    assert (cache.hits, cache.misses) == (1, 1)


def test_contains_does_not_break_stats():
    cache = LRUCache(2)
    cache.put("a", 1)
    assert "a" in cache
    assert "b" not in cache


def test_delete_and_clear():
    cache = LRUCache(3)
    cache.put("a", 1)
    assert cache.delete("a") is True
    assert cache.delete("a") is False
    cache.put("b", 2)
    cache.clear()
    assert len(cache) == 0


def test_validation():
    with pytest.raises(ValueError):
        LRUCache(0)
    with pytest.raises(ValueError):
        LRUCache(1, ttl=0)
    with pytest.raises(ValueError):
        LRUCache(1.5)
