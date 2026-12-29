# slowlog

Summarises an access log. The answers are right, but the time explodes as the log grows.

```
python3 gen.py 3000 > access.log
time python3 slowlog.py access.log
```

Goal: 1,000,000 lines in under 5 seconds on an ordinary laptop, using only the Python standard library, with exactly the same output. Log lines are always in time order. Bonus: memory that doesn't grow with the number of lines.
