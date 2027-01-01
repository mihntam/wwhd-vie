# 26: Wave: Forest Haven and Hyrule

Spec: [spec.md](spec.md)

**What to build:** 9 batches of `message2_msbt` with 301 messages are in Vietnamese: the Deku Tree, the Koroks, Makar, and Princess Zelda in Hyrule.
Branch: `wave/26-forest-haven-and-hyrule`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator and one reviewer for all its batches. The translator works batch by batch, and both write
one file per batch.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d049, d050, d051, d053 | 150 | sonnet | opus |
| d052, d054, d055, d056 | 126 | sonnet | opus |
| d057 | 25 | sonnet | opus |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [x] Every batch was approved by a reviewer who did not translate it
- [x] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [x] The batches are exported and `tools/validate.py` reports no errors
- [x] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
