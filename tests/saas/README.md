# Daybook pilot

Run from the repository root. Only synthetic local data is supported.

| Surface | Check | Pass condition |
| --- | --- | --- |
| / | Keyboard, invalid amount, charge, credit, long name, reload and exit | Correct balance, no horizontal overflow, no browser exceptions or axe violations at 390 and 1280 pixels |
| /entries | Two session keys, tenant history, retry, validation | Isolated rows and balances, one write per request ID |
| Accounting | Harness2 parallel and sequential outputs | Both selected totals agree with the application and the independent expected values |

Use a fresh temporary SQLite file per server and an isolated browser context per viewport.
Stop on any unexpected network destination, private data or failed assertion.
