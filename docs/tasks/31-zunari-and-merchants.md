# 31: Wave: Zunari and merchants

Spec: [spec.md](spec.md)

**What to build:** 9 batches of `message3_msbt` with 287 messages are in Vietnamese: the trade of Zunari and the traveling merchants.
Branch: `wave/31-zunari-and-merchants`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator. Rows with the same R number share one reviewer, who starts when all of them are translated
and writes one review file per batch. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d091 | 32 | sonnet | R1 (opus) |
| d092 | 34 | sonnet | R1 (opus) |
| d093 | 32 | sonnet | R1 (opus) |
| d094 | 29 | sonnet | R2 (opus) |
| d095 | 32 | sonnet | R2 (opus) |
| d096 | 29 | sonnet | R2 (opus) |
| d097 | 38 | sonnet | R3 (opus) |
| d098 | 29 | sonnet | R2 (opus) |
| d099 | 32 | sonnet | R3 (opus) |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The mod was built, because this is the last wave of the archive, and the user received the build
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
