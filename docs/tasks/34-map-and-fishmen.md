# 34: Wave: Map and fishmen

Spec: [spec.md](spec.md)

**What to build:** 8 batches of `message4_msbt` with 237 messages are in Vietnamese: the map screen, Dampa, and the hints of the fishmen.
Branch: `wave/34-map-and-fishmen`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator and one reviewer for all its batches. The translator works batch by batch, and both write
one file per batch.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d116, d117, d118 | 111 | haiku | sonnet |
| d119, d120, d121, d122, d123 | 126 | sonnet | opus |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
