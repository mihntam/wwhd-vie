# 26: Wave: Forest Haven and Hyrule

Spec: [spec.md](spec.md)

**What to build:** 9 batches of `message2_msbt` with 301 messages are in Vietnamese: the Deku Tree, the Koroks, Makar, and Princess Zelda in Hyrule.
Branch: `wave/26-forest-haven-and-hyrule`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator. Rows with the same R number share one reviewer, who starts when all of them are translated
and writes one review file per batch. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d049 | 40 | sonnet | R1 (opus) |
| d050 | 40 | sonnet | R1 (opus) |
| d051 | 35 | sonnet | R1 (opus) |
| d052 | 38 | sonnet | R2 (opus) |
| d053, d054 | 60 | sonnet | R2 (opus) |
| d055 | 32 | sonnet | R3 (opus) |
| d056, d057 | 56 | sonnet | R3 (opus) |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
