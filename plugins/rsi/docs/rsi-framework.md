---
doc-type: framework
id: rsi-framework
status: approved
date: 2026-09-03
owner: Kim
scope: plugin
audience: human, planner, builder, reviewer
---
# The RSI framework: three archetypes and what rate-limits each

The one place RSI's vocabulary is stated (`prd-rsi` OUT-11, `spec-rsi` REQ-C1-11,
`ratified-design-rsi` C9). A Council member, or any later RSI member, cites this file; it never
restates an archetype definition, a rate-limiter, or Council's compensating moves inline
(AC-C1-11 sweeps for exactly that).

## Why RSI exists

An underspecified problem has no cheap formal verifier, and a single agent working it alone
produces one convincing answer checked only by the agent that produced it (`idr-0001`'s bar:
a convincing wrong answer with a sincere report of compliance). RSI is reflective critique that
is structurally forced to be independent, evidence-linked, and computed rather than declared
(`prd-rsi` Problem).

## The three archetypes

| Archetype | Mechanism | Rate-limiting factor |
|---|---|---|
| Apprentice | Self-critique or jury-critique: an answer is reflected on and revised by the same model, or by a panel of it. | Correlated blind spots. Same weights, same training, same holes; there is no ground truth unless verification is forced, and any relay between critics can homogenize them toward agreement. |
| Ratchet | A verification loop with an executable check: propose, test, keep only what survives, repeat. | Needs a cheap formal verifier. Without one the ratchet has no teeth; with one it is the right tool on its own, and Council is explicitly the wrong tool (`prd-rsi` Non-goals). |
| Cartographer | Diversity over a position space: many distinct starting points kept alive long enough for stepping stones to be tested rather than pruned early. | Coverage without selection. Diversity alone yields a map with no verdict; it needs a Ratchet to test stones and something to decide when the map is done. |

## The composition rule

An instance that layers archetypes must name which archetype it is built on and which
archetype's failure mode each added move closes. A member that cannot state the rate-limiter
its own design compensates for has not finished its design (`prd-rsi` OUT-11 fail condition).

## Where Council sits

Council (wave 1) is an Apprentice with a jury: judge diversity comes from *n* stance-seeded
agents instead of one self-critic, so its rate-limiter is the Apprentice's. Three moves
compensate (`docs/source/council-plugin-design.md` §0, `ratified-design-rsi` Mechanisms):

1. A verification quota embeds a Ratchet in every round: claims get tested, not only argued.
2. Stance diversity plus model-tier mixing is a small Cartographer over the position space:
   stepping stones survive long enough to be tested.
3. The conductor is a protocol, not a participant: anonymization, deduplication, and
   convergence are computed by scripts, and the conductor's judgment is confined to a closed list.

A future Apprentice, Ratchet, or Cartographer member lands as a sibling skill group under
`plugins/rsi/` and cites this file the same way (`ratified-design-rsi` C9).
