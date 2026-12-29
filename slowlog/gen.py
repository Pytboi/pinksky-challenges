"""Write a repeatable fake access log: python3 gen.py LINES > access.log"""
import random
import sys

rng = random.Random(2027)
ts = 1_798_000_000
for _ in range(int(sys.argv[1])):
    ts += rng.choice((0, 0, 1, 2, 5, 30))
    ip = f"10.0.0.{rng.randrange(1, 255)}"
    url = f"/item/{int(rng.paretovariate(0.8)) % 5000}"
    print(ts, ip, rng.choice(("GET", "GET", "POST")), url, rng.choice((200, 200, 404, 500)),
          int(rng.lognormvariate(4, 1)))
