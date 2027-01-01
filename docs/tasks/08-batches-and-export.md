# 08: Make batches and export finished ones

Spec: [spec.md](spec.md)

**What to build:** The lead can turn the extracted text and the tables into batches, and turn finished batches
into translation files. Line wrapping comes later, in ticket 15.

**Blocked by:**

- [05 Build a mod that tests the fonts](05-font-test-mod.md)

**Status:** ready-for-agent

- [ ] Working ids have the form `archive:id`
- [ ] A batch has 20-40 messages and never cuts a scene; a longer scene is its own batch or is split at a
      marked point
- [ ] Each batch carries speaker, listener, scene, the matching pronoun and glossary rows, and the end of the
      previous scene
- [ ] Soft line breaks in dialogue are joined and only new text boxes are marked; choices, signs, letters and
      menus keep their breaks
- [ ] A removed or altered control token is caught before export
- [ ] Parked lines are left out of the export and listed with their reasons
- [ ] No message is lost or repeated
- [ ] The state of every batch can be read from files, so that a new session can resume
- [ ] Files with English text are written only to git-ignored folders
