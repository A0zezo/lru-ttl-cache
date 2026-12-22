"""Run a skewed access pattern through the cache and report what it saved."""
import random

from lrucache import LRUCache

rng = random.Random(7)
# 80% of requests go to 20% of the keys, which is the shape a cache is supposed to exploit
keys = [f"user:{index}" for index in range(200)]
hot = keys[:40]

cache = LRUCache(capacity=40)
requests = 2000
for _ in range(requests):
    key = rng.choice(hot) if rng.random() < 0.8 else rng.choice(keys)
    if cache.get(key) is None:
        cache.put(key, f"profile of {key}")

hits = cache.hits
print(f"{requests} requests over {len(keys)} keys, cache capacity {cache.capacity}")
print(f"  hits: {hits} ({hits / requests:.1%}), misses: {cache.misses}")
print(f"  evictions: {cache.evictions}, expirations: {cache.expirations}")
print(f"  keys held at the end: {len(cache)}")

print()
small = LRUCache(capacity=5)
for index in range(12):
    small.put(f"k{index}", index)
print(f"capacity 5, 12 inserts: held {len(small)} keys, evicted {small.evictions}")
print(f"  oldest keys gone, newest kept: {[key for key in ('k7', 'k8', 'k9', 'k10', 'k11') if small.get(key) is not None]}")

print()
class Clock:
    def __init__(self):
        self.now = 0.0
    def __call__(self):
        return self.now

clock = Clock()
timed = LRUCache(capacity=10, ttl=30, clock=clock)
timed.put("token", "abc")
clock.now = 29
print(f"at t=29s the token is present: {timed.get('token') is not None}")
clock.now = 31
print(f"at t=31s the token is gone: {timed.get('token') is None}, expirations {timed.expirations}")
