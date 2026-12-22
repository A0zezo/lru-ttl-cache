# lru-ttl-cache

An LRU cache with optional per-entry expiry and the counters that show whether it is working: hits, misses, evictions and expirations. The demo runs a skewed access pattern, which is the shape a cache is supposed to exploit.

## Layout

```
lrucache/cache.py     LRUCache
tests/test_cache.py   8 tests
demo.py               the run below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
2000 requests over 200 keys, cache capacity 40
  hits: 1234 (61.7%), misses: 766
  evictions: 726, expirations: 0
  keys held at the end: 40

capacity 5, 12 inserts: held 5 keys, evicted 7
  oldest keys gone, newest kept: ['k7', 'k8', 'k9', 'k10', 'k11']

at t=29s the token is present: True
at t=31s the token is gone: True, expirations 1
```

`python -m pytest -q`:

```
........                                                                 [100%]
8 passed in 0.01s
```

## What the numbers say

- 2000 requests over 200 keys with capacity 40 and an 80/20 access pattern: 1234 hits, 61.7%, and 726 evictions.
- Capacity 5 with 12 inserts evicts 7 and keeps the newest 5, in least-recently-used order: a read counts as use, so a key touched again survives.
- With a 30-second TTL, a value is still there at 29 seconds and gone at 31, and the expiration is counted rather than silently dropped.
- Updating an existing key does not evict anything.

## Limits

- Expiry is checked on read. An expired entry keeps its memory until it is touched or pushed out by an eviction, so a cache full of dead keys stays full. There is no background sweeper.
- Not thread-safe. A lock around the cache is the caller's job.
- Capacity counts entries, not bytes, so one huge value can fill the cache.
- One TTL for the whole cache, set at construction. No per-key override and no refresh-on-read.
- `key in cache` goes through `get`, so membership checks count as hits and misses.
