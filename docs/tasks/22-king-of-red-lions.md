# 22: Wave: King of Red Lions

Spec: [spec.md](spec.md)

**What to build:** 7 batches of `message_msbt` with 195 messages are in Vietnamese: the King of Red Lions, the narration, and Grandma.
Branch: `wave/22-king-of-red-lions`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator. Rows with the same R number share one reviewer, who starts when all of them are translated
and writes one review file per batch. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d015, d016 | 55 | sonnet | R1 (opus) |
| d017 | 36 | sonnet | R1 (opus) |
| d018, d019 | 49 | sonnet | R2 (opus) |
| d021, d022 | 55 | sonnet | R2 (opus) |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
