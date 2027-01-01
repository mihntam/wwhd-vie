# 27: Wave: Dragon Roost

Spec: [spec.md](spec.md)

**What to build:** 9 batches of `message2_msbt` with 300 messages are in Vietnamese: the boat in Hyrule and the Tower of the Gods, and the Rito on Dragon Roost Island.
Branch: `wave/27-dragon-roost`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator. Rows with the same R number share one reviewer, who starts when all of them are translated
and writes one review file per batch. Run at most 4 subagents at once.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d058 | 40 | sonnet | R1 (opus) |
| d059 | 40 | sonnet | R1 (opus) |
| d060 | 27 | sonnet | R1 (opus) |
| d061 | 39 | sonnet | R2 (opus) |
| d062, d063 | 59 | sonnet | R2 (opus) |
| d064 | 22 | sonnet | R2 (opus) |
| d065 | 40 | sonnet | R3 (opus) |
| d066 | 33 | sonnet | R3 (opus) |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [ ] Every batch was approved by a reviewer who did not translate it
- [ ] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [ ] The batches are exported and `tools/validate.py` reports no errors
- [ ] The mod was built, because this is the last wave of the archive, and the user received the build
- [ ] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
