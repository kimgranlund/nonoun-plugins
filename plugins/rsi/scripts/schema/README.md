# scripts/schema/

Home of Council's typed-record JSON Schemas (ratified-design-rsi C6: every inter-part message is
a normative schema file, never a sketch), draft 2020-12, field-for-field with requirements corpus
section 7. Ticket #317 authored all six files below.

| File | Record | Corpus section |
|---|---|---|
| `stance.json` | Stance (posture, evidence standard, priority order, risk appetite, default move, declared blind spot, model tier) | `docs/source/council-requirements.md` §7.1, design §4 Stance |
| `brief.json` | Brief (the frozen, hashed phase-1 artifact Team 2 receives cold) | requirements §7.2, design §4 Brief |
| `position.json` | Position (one participant's return per round: thesis, claims, agreement vector, objections, verifications, concessions) | requirements §7.3, design §4 Position |
| `field.json` | Field (the anonymized per-recipient view `relay.py` emits) | requirements §7.4, design §4 Field |
| `verdict.json` | Verdict (`converge.py`'s computed round outcome and status) | requirements §7.5, design §4 Verdict |
| `run.json` | Run configuration (`run.json`, persisted before any spawn, config surface §11, `cost` field unread this wave per ratified-design-rsi C12) | requirements §7.7, §11 |

Word/sentence caps (`str(n)`, `sent(n)`) are not expressible in JSON Schema alone; `scripts/validate.py`
(#317) enforces them alongside these schemas. Each file is self-contained (local `$defs`/`$ref`
only, no cross-file references), so a schema can be read or validated against on its own.
`relay.py`, `converge.py`, `stances.py`, and `ledger.py` (#318 through #321) read these files too,
never a hand-rolled shape check.
