# 28: Wave: Medli and the mail

Spec: [spec.md](spec.md)

**What to build:** 7 batches of `message3_msbt` with 227 messages are in Vietnamese: Medli, Koboli, Baito, and the bomb heist of the pirates.
Branch: `wave/28-medli-and-the-mail`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator. Rows with the same R number share one reviewer, who starts when all of them are translated
and writes one review file per batch. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d067, d068 | 57 | sonnet | R1 (opus) |
| d069 | 39 | sonnet | R1 (opus) |
| d070 | 28 | sonnet | R2 (opus) |
| d071 | 36 | sonnet | R2 (opus) |
| d072 | 30 | sonnet | R2 (opus) |
| d073 | 37 | sonnet | R3 (opus) |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
