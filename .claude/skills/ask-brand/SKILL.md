---
name: ask-brand
description: >
  The /ask-brand slash command for the smoke brand corpus in this repo — command surface
  only, never model-routed (the smoke-facts skill owns automatic consult routing; this is
  the human-typed menu entry point).
disable-model-invocation: true
user-invocable: true
argument-hint: "[question about the brand]"
---

# ask-brand

Request: `$ARGUMENTS`

Answer from the **smoke-facts** consult skill's corpus — never from memory. Cite the source
document/section for every claim. If the corpus has no answer, say so plainly rather than
filling the gap with a plausible-sounding guess.
