# 21: Wave: Menu and signs

Spec: [spec.md](spec.md)

**What to build:** 8 batches of `message_msbt` with 210 messages are in Vietnamese: item names, item explanations, help texts, signs and stone tablets.
Branch: `wave/21-menu-and-signs`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator and one reviewer for all its batches. The translator works batch by batch, and both write
one file per batch.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d007, d008, d009, d010, d011, d014 | 146 | haiku | sonnet |
| d012, d013 | 64 | haiku | sonnet |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [x] Every batch was approved by a reviewer who did not translate it
- [x] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [x] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
