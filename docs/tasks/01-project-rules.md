# 01: Record the agreed rules

Spec: [spec.md](spec.md)

**What to build:** A fresh agent can read the project rules and work the way the user agreed, without this
planning session. The rules cover the order of work, the roles of lead, translator and reviewer, git handling,
parked lines, the listener `-`, and working ids. The terms of the spec get their own glossary of terms, which
is separate from the game glossary table.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] Every orchestration, git and groundwork decision of the spec is in the project rules, without
      contradicting older rules
- [ ] `GLOSSARY.md` defines scene, batch, wave, parked line, lead, translator and reviewer, and holds no
      implementation details
- [ ] The rules point to the task folder and say how a new session finds the next ticket
- [ ] The batch size is stated in messages: 20-40, never cutting a scene
