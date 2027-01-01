# 07: Validate lines without a listener and menu letters

Spec: [spec.md](spec.md)

**What to build:** The validator accepts messages that address nobody, and reports letters that a menu font
lacks.

**Blocked by:**

- [05 Build a mod that tests the fonts](05-font-test-mod.md)

**Status:** ready-for-agent

- [ ] A message with the listener `-` needs no pronoun row; all other checks still apply
- [ ] An unknown speaker or listener still stops a translated line
- [ ] Letters missing from a menu font are reported for the layouts that use that font
- [ ] Existing tests pass, and each new rule has one
