# datekit

Date helpers with no tests. Write them. Some functions don't do what this page promises, and good tests will show which.

| Function | Promise |
| --- | --- |
| `is_leap(year)` | Gregorian leap years |
| `days_in_month(year, month)` | Number of days, for months 1 to 12. Anything else raises `ValueError` |
| `add_months(day, months)` | Same day, `months` later (or earlier, if negative). If the day doesn't exist, the last day of that month |
| `parse_duration(text)` | Seconds in strings like `1h30m`. Any text that isn't fully a duration raises `ValueError` |
| `workdays_between(start, end)` | Monday to Friday days, counting `start` and not `end`. Negative if `end` is before `start`, with the same size as the reverse call |
| `humanize(seconds)` | The largest unit that fits, rounded: `1 minute`, `2 hours`, `1 second` |
| `overlap(a_start, a_end, b_start, b_end)` | Whether two half-open ranges `[start, end)` share any time |

Send a pull request with a `test_datekit.py` that runs with `python3 -m unittest`. Fixes and better docs are welcome in the same pull request.
