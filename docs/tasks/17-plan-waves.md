# 17: Write the wave tickets

Spec: [spec.md](spec.md)

**What to build:** The remaining dialogue is divided into waves of about 8 batches, each with its own ticket,
so that any session can pick up the next one.

**Blocked by:**

- [16 Translate the opening on Outset Island](16-pilot.md)

**Status:** done

- [x] Every remaining dialogue message belongs to exactly one wave ticket
- [x] Wave tickets are numbered from 20, name their batches, and contain no English game text
- [x] Each wave ticket requires: independent review, at most two correction rounds, no validator errors, one
      squash merge into `dev`, and a report with about 10 sample lines and the open questions
- [x] Each wave ticket repeats the rule to stop new batches when 3 or more batches show the same kind of error
- [x] The last wave of each dialogue archive also makes a build
- [x] Ticket 19 lists all wave tickets as blockers
