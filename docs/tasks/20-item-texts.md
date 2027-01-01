# 20: Wave: Item texts

Spec: [spec.md](spec.md)

**What to build:** 6 batches of `message_msbt` with 206 messages are in Vietnamese: the texts for getting an item.
Branch: `wave/20-item-texts`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator. Rows with the same R number share one reviewer, who starts when all of them are translated
and writes one review file per batch. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d001, d002 | 52 | haiku | R1 (sonnet) |
| d003 | 40 | haiku | R1 (sonnet) |
| d004 | 40 | haiku | R2 (sonnet) |
| d005 | 40 | haiku | R2 (sonnet) |
| d006 | 34 | haiku | R2 (sonnet) |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
