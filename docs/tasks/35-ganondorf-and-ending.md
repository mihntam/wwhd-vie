# 35: Wave: Ganondorf and ending

Spec: [spec.md](spec.md)

**What to build:** 8 batches of `message4_msbt` with 214 messages are in Vietnamese: Kamo, the Salvage Corp., Ganondorf and the ending.
Branch: `wave/35-ganondorf-and-ending`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator. Rows with the same R number share one reviewer, who starts when all of them are translated
and writes one review file per batch. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d124, d125 | 44 | sonnet | R1 (opus) |
| d126, d127 | 54 | sonnet | R1 (opus) |
| d128, d129 | 58 | sonnet | R2 (opus) |
| d130, d131 | 58 | sonnet | R2 (opus) |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
