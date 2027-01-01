# 29: Wave: Windfall families and auction

Spec: [spec.md](spec.md)

**What to build:** 8 batches of `message3_msbt` with 226 messages are in Vietnamese: the two families of Windfall Island, the auction, Gummy and Salvatore.
Branch: `wave/29-windfall-families-and-auction`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator and one reviewer. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d074, d075 | 57 | sonnet | opus |
| d076 | 26 | sonnet | opus |
| d077, d078 | 52 | sonnet | opus |
| d079 | 35 | sonnet | opus |
| d080, d081 | 56 | sonnet | opus |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
