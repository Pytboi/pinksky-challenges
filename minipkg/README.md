# minipkg

A tiny package installer with a private index, a public index and a lockfile.

```
python3 demo.py
python3 minipkg.py demo/lock.json --private demo/private --public demo/public
```

The attacker can publish anything to the public index, but can't change the private index or the lockfile. Installing should never write outside the package's own folder, and should never swap a company package for someone else's.
