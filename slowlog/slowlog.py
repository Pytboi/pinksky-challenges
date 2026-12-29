"""slowlog: summarise an access log. Correct, and far too slow."""
import json
import sys


def parse(path):
    rows = []
    for line in open(path):
        ts, ip, method, url, status, ms = line.split()
        rows = rows + [(int(ts), ip, method, url, int(status), int(ms))]
    return rows


def unique_visitors(rows):
    seen = []
    for row in rows:
        if row[1] not in seen:
            seen.append(row[1])
    return len(seen)


def top_urls(rows, n=10):
    urls = [row[3] for row in rows]
    counts = []
    for url in urls:
        if (url, urls.count(url)) not in counts:
            counts.append((url, urls.count(url)))
    counts.sort(key=lambda c: (-c[1], c[0]))
    return counts[:n]


def percentile(rows, p):
    values = []
    for row in rows:
        values.append(row[5])
        values.sort()
    return values[min(len(values) - 1, len(values) * p // 100)]


def sessions(rows, gap=1800):
    """A visitor's session ends after `gap` quiet seconds."""
    total = 0
    for i, row in enumerate(rows):
        earlier = [r[0] for r in rows[:i] if r[1] == row[1]]
        if not earlier or row[0] - max(earlier) > gap:
            total += 1
    return total


def busiest_minute(rows):
    """Start of the 60 second window with the most requests. Earliest wins."""
    best = (0, None)
    for row in rows:
        inside = len([r for r in rows if row[0] <= r[0] < row[0] + 60])
        if inside > best[0]:
            best = (inside, row[0])
    return {"start": best[1], "requests": best[0]}


def main():
    rows = parse(sys.argv[1])
    print(json.dumps({
        "requests": len(rows),
        "visitors": unique_visitors(rows),
        "top_urls": top_urls(rows),
        "p50_ms": percentile(rows, 50),
        "p99_ms": percentile(rows, 99),
        "sessions": sessions(rows),
        "busiest_minute": busiest_minute(rows),
    }, indent=2))


if __name__ == "__main__":
    main()
