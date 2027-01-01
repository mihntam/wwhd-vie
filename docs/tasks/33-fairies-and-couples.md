# 33: Wave: Fairies and couples

Spec: [spec.md](spec.md)

**What to build:** 8 batches of `message4_msbt` with 224 messages are in Vietnamese: the Great Fairies, Beedle, Kreeb, Anton, Candy, Kane and Salvatore.
Branch: `wave/33-fairies-and-couples`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator and one reviewer. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d108, d109 | 59 | sonnet | opus |
| d110, d111 | 47 | sonnet | opus |
| d112 | 33 | sonnet | opus |
| d113, d114 | 50 | sonnet | opus |
| d115 | 35 | sonnet | opus |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
