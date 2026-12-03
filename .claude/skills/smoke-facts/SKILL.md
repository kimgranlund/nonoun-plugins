---
name: smoke-facts
description: >
  Consults the smoke brand corpus living in this repo at `plugins/brand-design/skills/file-brand/assets/calibration/corpus` — its cultural
  foundation, positioning, identity, voice, and tokens. Use when working on, referencing, or
  extending the smoke brand, or when another skill/agent needs a grounded brand fact with a
  citation rather than an assumption. NOT for changing or extending the corpus itself — edit
  the corpus documents directly, this skill only reads them.
disable-model-invocation: false
user-invocable: false
---

# smoke-facts

Reads the **smoke** brand corpus in place at `plugins/brand-design/skills/file-brand/assets/calibration/corpus` (this repo's own live copy —
never a bundled snapshot; the corpus IS this repo). Prefer the bundled `brand-corpus` MCP
(`list_brand_documents` / `search_brand` / `fetch_brand_section` / `outline_brand_document` /
`get_brand_tokens`, wired in `.mcp.json`) when it's available; otherwise Grep `plugins/brand-design/skills/file-brand/assets/calibration/corpus`
for the term first, then read the matched file(s) — starting from `INDEX.md` if present (it
exists only when the corpus was `--snapshot`-baked; a linked corpus has none, so fall back to
reading files in layer order, `01-…` upward).

**Layers present:** 01-foundation, 02-identity

The corpus follows the canonical brand layers (01-foundation … 08-evaluation). **01-foundation is load-bearing** — everything else descends from it; don't contradict it.
Every answer cites the document/section it came from — never assert a brand fact from memory.
