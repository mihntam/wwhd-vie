# 32: Wave: Lenzo and townsfolk

Spec: [spec.md](spec.md)

**What to build:** 8 batches of `message4_msbt` with 244 messages are in Vietnamese: Lenzo, Obli and Willi, and more people of Windfall Island.
Branch: `wave/32-lenzo-and-townsfolk`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator and one reviewer for all its batches. The translator works batch by batch, and both write
one file per batch.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d100, d101, d102, d103, d104 | 138 | haiku | haiku |
| d105, d106, d107 | 106 | haiku | haiku |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
