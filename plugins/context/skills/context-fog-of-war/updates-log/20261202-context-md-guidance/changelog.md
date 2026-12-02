---
date: 2026-12-02
slug: context-md-guidance
requested_by: T-0928 (treat CONTEXT.md as a guide)
harness: Claude Code
model: claude-sonnet-5-5
authors:
  - role: solo
    agent: T-0928 solo L1
    model: claude-sonnet-5-5
    did: Added CONTEXT.md to guide discovery in audit.py and to the guidance names in diagnostics.py, with a test each.
verification: 74 unittest methods pass; both new tests fail with the script change reverted.
---

## Added

- `tests/test_audit.py` `test_discovery_guide_context_md` and `tests/test_diagnostics.py` `test_context_md_is_guidance_read`, each with a negative control.

## Changed

- `scripts/audit.py`: the `guide` discovery class matches `**/CONTEXT.md` beside `AGENTS.md` and `CLAUDE.md`.
- `scripts/diagnostics.py`: a read of a `CONTEXT.md` counts as a guidance read (late-guidance, broken-reference provenance); the detector rule text names it.

## Open

- None.
