# 35: Wave: Ganondorf and ending

Spec: [spec.md](spec.md)

**What to build:** 8 batches of `message4_msbt` with 214 messages are in Vietnamese: Kamo, the Salvage Corp., Ganondorf and the ending.
Branch: `wave/35-ganondorf-and-ending`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** done

Each row is one translator and one reviewer for all its batches. The translator works batch by batch, and both write
one file per batch.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d124, d125, d126, d127, d128, d131, d129, d130 | 214 | haiku | haiku |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [x] Every batch was approved by a reviewer who did not translate it
- [x] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [x] The batches are exported and `tools/validate.py` reports no errors
- [x] The wave went into `dev` as one squash merge, without game data
- [x] The user received a report with about 10 sample lines and the open questions
