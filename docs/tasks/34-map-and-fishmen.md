# 34: Wave: Map and fishmen

Spec: [spec.md](spec.md)

**What to build:** 8 batches of `message4_msbt` with 237 messages are in Vietnamese: the map screen, Dampa, and the hints of the fishmen.
Branch: `wave/34-map-and-fishmen`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator. Rows with the same R number share one reviewer, who starts when all of them are translated
and writes one review file per batch. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d116 | 40 | haiku | R1 (sonnet) |
| d117 | 40 | haiku | R1 (sonnet) |
| d118 | 31 | haiku | R1 (sonnet) |
| d119, d120 | 52 | sonnet | R2 (opus) |
| d121, d122 | 53 | sonnet | R2 (opus) |
| d123 | 21 | sonnet | R3 (opus) |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
