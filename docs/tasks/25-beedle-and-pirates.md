# 25: Wave: Beedle and pirates

Spec: [spec.md](spec.md)

**What to build:** 8 batches of `message2_msbt` with 259 messages are in Vietnamese: Beedle, the pirate ship and the Forsaken Fortress.
Branch: `wave/25-beedle-and-pirates`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator. Rows with the same R number share one reviewer, who starts when all of them are translated
and writes one review file per batch. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d041 | 38 | sonnet | R1 (opus) |
| d042 | 32 | sonnet | R1 (opus) |
| d043, d044 | 51 | sonnet | R2 (opus) |
| d045 | 32 | sonnet | R1 (opus) |
| d046 | 40 | sonnet | R2 (opus) |
| d047 | 39 | sonnet | R3 (opus) |
| d048 | 27 | sonnet | R2 (opus) |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
