# User acceptance test: Call List v1

Run against the deployed app or `make serve`. Each case maps to a user story in
[REQUIREMENTS.md](REQUIREMENTS.md). Automated equivalents: `tests/test_api.py`
(API) and `web/src/app/CallList.test.tsx` (UI).

| ID | Story | Steps | Expected | Automated |
|---|---|---|---|---|
| UAT-01 | US-1 | Open `/app/calls` | Territory picker lists 60 territories with prescriber and target counts | ✓ |
| UAT-02 | US-1 | Pick territory 12, copy URL, open in a new tab | Same territory shown; URL has `?t=12` | ✓ |
| UAT-03 | US-2 | Look at the first 20 rows | All are targets, ordered by opportunity, highest first | ✓ |
| UAT-04 | US-2 | Turn off "targets only" | Non-targets appear after targets; URL has `&all=1` | manual |
| UAT-05 | US-3 | Read the reason on the first 10 rows | Plain English with a readable value (claims, %), no log scale | ✓ |
| UAT-06 | US-3 | Find a prescriber with no model explanation | Reason cell is empty, not invented | manual |
| UAT-07 | US-4 | Open a prescriber | 2025 forecast shown as low–high with probability still writing | manual |
| UAT-08 | US-5 | Click CSV with filters on | File opens in Excel; rows match the screen; filters honoured | ✓ |
| UAT-09 | US-6 | Resize to 375 px | Cards, no horizontal scroll | manual |
| UAT-10 | US-6 | Print preview | Navigation hidden; list readable on A4 | manual |
| UAT-11 | US-7 | Tab through the page; open and close a prescriber | Focus visible; drawer traps focus and returns it on close | manual |
| UAT-12 | NFR | Time the territory request | < 1 s | manual |
| UAT-13 | NFR | Call `/api/health` | `status: ok`, version and pipeline run shown | ✓ |

**Sign-off**

| Role | Name | Date | Result |
|---|---|---|---|
| Business owner (Sales Ops) | | | |
| District manager (pilot district) | | | |
| Analytics | | | |
