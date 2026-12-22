"""An LRU cache with optional per-entry expiry, plus the counters that tell you if it is working.

Least-recently-used eviction keeps the working set: a read counts as use, so a hot key survives while
cold ones age out. The TTL is checked on read, which means an expired entry occupies memory until it is
touched or evicted, and the hit/miss/eviction/expiration counters make that visible instead of hidden.
"""
from __future__ import annotations

import time
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int, ttl: float | None = None, clock=None):
        if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity < 1:
            raise ValueError("capacity must be a positive integer")
        if ttl is not None and ttl <= 0:
            raise ValueError("ttl must be positive when given")
        self.capacity = capacity
        self.ttl = ttl
        self._clock = clock or time.monotonic
        self._data: OrderedDict = OrderedDict()
        self.hits = 0
        self.misses = 0
        self.evictions = 0
        self.expirations = 0

    def _expired(self, stored_at: float) -> bool:
        return self.ttl is not None and (self._clock() - stored_at) >= self.ttl

    def get(self, key, default=None):
        entry = self._data.get(key)
        if entry is None:
            self.misses += 1
            return default
        stored_at, value = entry
        if self._expired(stored_at):
            del self._data[key]
            self.expirations += 1
            self.misses += 1
            return default
        self._data.move_to_end(key)
        self.hits += 1
        return value

    def put(self, key, value):
        if key in self._data:
            self._data[key] = (self._clock(), value)
            self._data.move_to_end(key)
            return
        if len(self._data) >= self.capacity:
            self._data.popitem(last=False)
            self.evictions += 1
        self._data[key] = (self._clock(), value)

    def delete(self, key) -> bool:
        if key in self._data:
            del self._data[key]
            return True
        return False

    def clear(self) -> None:
        self._data.clear()

    def __contains__(self, key) -> bool:
        return self.get(key, _MISSING) is not _MISSING

    def __len__(self) -> int:
        return len(self._data)

    def __repr__(self) -> str:
        return (f"LRUCache(capacity={self.capacity}, ttl={self.ttl}, size={len(self._data)}, "
                f"hits={self.hits}, misses={self.misses})")


_MISSING = object()
