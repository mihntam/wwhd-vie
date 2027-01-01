# 27: Wave: Dragon Roost

Spec: [spec.md](spec.md)

**What to build:** 9 batches of `message2_msbt` with 300 messages are in Vietnamese: the boat in Hyrule and the Tower of the Gods, and the Rito on Dragon Roost Island.
Branch: `wave/27-dragon-roost`.

**Blocked by:**

- [17 Write the wave tickets](17-plan-waves.md)

**Status:** ready-for-agent

Each row is one translator and one reviewer for all its batches. The translator works batch by batch, and both write
one file per batch.

| Batches | Messages | Translator | Reviewer |
| --- | --- | --- | --- |
| d058, d059, d060, d061 | 146 | sonnet | opus |
| d062, d063, d064, d065 | 121 | sonnet | opus |
| d066 | 33 | sonnet | opus |

If 3 or more batches show the same kind of error, open no new batch until the cause is fixed.

- [x] Every batch was approved by a reviewer who did not translate it
- [x] No batch had more than two correction rounds; lines that still failed are parked with a reason
- [x] The batches are exported and `tools/validate.py` reports no errors
- [x] The mod was built, because this is the last wave of the archive, and the user received the build
- [x] The wave went into `dev` as one squash merge, without game data
- [ ] The user received a report with about 10 sample lines and the open questions
