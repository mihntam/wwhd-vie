# 30: Wave: Windfall townsfolk

Spec: [spec.md](spec.md)

**What to build:** 9 batches of `message3_msbt` with 270 messages are in Vietnamese: Doc Bandam, Maggie, Tott, the Killer Bees, Mrs. Marie, Cannon and Zunari.
Branch: `wave/30-windfall-townsfolk`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator and one reviewer. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d082 | 34 | sonnet | opus |
| d083 | 28 | sonnet | opus |
| d084 | 37 | sonnet | opus |
| d085, d086 | 59 | sonnet | opus |
| d087 | 29 | sonnet | opus |
| d088 | 36 | sonnet | opus |
| d089, d090 | 47 | sonnet | opus |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
