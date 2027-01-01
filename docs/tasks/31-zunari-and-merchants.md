# 31: Wave: Zunari and merchants

Spec: [spec.md](spec.md)

**What to build:** 9 batches of `message3_msbt` with 287 messages are in Vietnamese: the trade of Zunari and the traveling merchants.
Branch: `wave/31-zunari-and-merchants`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator and one reviewer for all its batches. The translator works batch by batch, and both write
one file per batch.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d091, d092, d093, d094 | 127 | haiku | haiku |
| d095, d096, d097, d098 | 128 | haiku | haiku |
| d099 | 32 | haiku | haiku |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The mod was built, because this is the last wave of the archive, and the user received the build
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
