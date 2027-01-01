# 23: Wave: Outset Island

Spec: [spec.md](spec.md)

**What to build:** 8 batches of `message_msbt` with 213 messages are in Vietnamese: Orca, Sturgeon, Abe, Rose, Joel and Zill on Outset Island.
Branch: `wave/23-outset-island`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator. Rows with the same R number share one reviewer, who starts when all of them are translated
and writes one review file per batch. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d024 | 23 | sonnet | R1 (opus) |
| d025, d026 | 59 | sonnet | R1 (opus) |
| d027, d028 | 51 | sonnet | R2 (opus) |
| d029 | 34 | sonnet | R1 (opus) |
| d030, d031 | 46 | sonnet | R2 (opus) |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The mod was built, because this is the last wave of the archive, and the user received the build
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
