# 24: Wave: Letters and Tingle

Spec: [spec.md](spec.md)

**What to build:** 6 batches of `message2_msbt` with 184 messages are in Vietnamese: letters, Jabun, the king as a boat, and the Tingle family.
Branch: `wave/24-letters-and-tingle`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator and one reviewer. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d035, d036 | 42 | sonnet | opus |
| d037 | 38 | sonnet | opus |
| d038 | 40 | sonnet | opus |
| d039 | 34 | sonnet | opus |
| d040 | 30 | sonnet | opus |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
