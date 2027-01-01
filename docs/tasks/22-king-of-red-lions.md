# 22: Wave: King of Red Lions

Spec: [spec.md](spec.md)

**What to build:** 7 batches of `message_msbt` with 195 messages are in Vietnamese: the King of Red Lions, the narration, and Grandma.
Branch: `wave/22-king-of-red-lions`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator and one reviewer for all its batches. The translator works batch by batch, and both write
one file per batch.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d015, d016, d017, d018, d019 | 140 | sonnet | opus |
| d021, d022 | 55 | sonnet | opus |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [x] Every batch was approved by a reviewer who did not translate it
- [x] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [x] The batches are exported and `tools/validate.py` reports no errors
- [x] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
