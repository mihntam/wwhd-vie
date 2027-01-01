# 32: Wave: Lenzo and townsfolk

Spec: [spec.md](spec.md)

**What to build:** 8 batches of `message4_msbt` with 244 messages are in Vietnamese: Lenzo, Obli and Willi, and more people of Windfall Island.
Branch: `wave/32-lenzo-and-townsfolk`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator. Rows with the same R number share one reviewer, who starts when all of them are translated
and writes one review file per batch. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d100, d101 | 53 | sonnet | R1 (opus) |
| d102 | 30 | sonnet | R1 (opus) |
| d103, d104 | 55 | sonnet | R2 (opus) |
| d105 | 38 | sonnet | R2 (opus) |
| d106 | 28 | sonnet | R1 (opus) |
| d107 | 40 | sonnet | R3 (opus) |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
