# 26: Wave: Forest Haven and Hyrule

Spec: [spec.md](spec.md)

**What to build:** 9 batches of `message2_msbt` with 301 messages are in Vietnamese: the Deku Tree, the Koroks, Makar, and Princess Zelda in Hyrule.
Branch: `wave/26-forest-haven-and-hyrule`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator and one reviewer. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d049 | 40 | sonnet | opus |
| d050 | 40 | sonnet | opus |
| d051 | 35 | sonnet | opus |
| d052 | 38 | sonnet | opus |
| d053, d054 | 60 | sonnet | opus |
| d055 | 32 | sonnet | opus |
| d056, d057 | 56 | sonnet | opus |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
