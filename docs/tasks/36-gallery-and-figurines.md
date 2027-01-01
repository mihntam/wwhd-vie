# 36: Wave: Gallery and figurines

Spec: [spec.md](spec.md)

**What to build:** 9 batches of `message4_msbt` with 261 messages are in Vietnamese: Potova and Joanna, Manny, Carlov, Old Man Ho Ho, and the figurine texts.
Branch: `wave/36-gallery-and-figurines`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator. Rows with the same R number share one reviewer, who starts when all of them are translated
and writes one review file per batch. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d132, d133 | 49 | sonnet | R1 (opus) |
| d134, d135 | 52 | sonnet | R1 (opus) |
| d136 | 26 | sonnet | R2 (opus) |
| d137 | 40 | haiku | R3 (sonnet) |
| d138 | 40 | haiku | R3 (sonnet) |
| d139, d140 | 54 | haiku | R4 (sonnet) |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The mod was built, because this is the last wave of the archive, and the user received the build
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
