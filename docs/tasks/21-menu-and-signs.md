# 21: Wave: Menu and signs

Spec: [spec.md](spec.md)

**What to build:** 8 batches of `message_msbt` with 210 messages are in Vietnamese: item names, item explanations, help texts, signs and stone tablets.
Branch: `wave/21-menu-and-signs`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator. Rows with the same R number share one reviewer, who starts when all of them are translated
and writes one review file per batch. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d007, d008 | 43 | haiku | R1 (sonnet) |
| d009, d010 | 42 | haiku | R1 (sonnet) |
| d011 | 40 | haiku | R2 (sonnet) |
| d012 | 36 | haiku | R2 (sonnet) |
| d013, d014 | 49 | haiku | R3 (sonnet) |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
