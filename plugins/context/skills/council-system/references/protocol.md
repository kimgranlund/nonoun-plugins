# Protocol and convergence

Load when choosing or writing a council's protocol, its visibility matrix, its convergence rule, or the shape of its verdict and dissent record.

## Visibility matrix

Write one in `COUNCIL.md` for every protocol the council runs. Rows are participants, columns are what exists at that step; a cell is "yes", "no" or "anonymous".

Blind fan-out, one wave:

| Participant | Input | Own output | Peer outputs | Peer identities | Moderator notes |
|---|---|---|---|---|---|
| Seat | yes | yes | no | no | no |
| Moderator | yes | n/a | yes | yes | yes |
| Chair | yes | n/a | yes | yes, for the verdict | no |

Deliberation round after a blind pass:

| Participant | Input | Own output | Peer outputs | Peer identities | Earlier rounds |
|---|---|---|---|---|---|
| Seat | yes | yes | anonymous | no | own only |
| Moderator | yes | n/a | yes | yes | yes |

The matrix is the protocol's contract. A view builder or a review checks each dispatch against it.

## Blind fan-out

- All seats go out in one dispatch wave with the same input, before any return is read. A seat dispatched after a return has been read is not blind.
- Each dispatch is unnamed: the seat sees its own persona, never a roster or a peer's name.
- The moderator collects returns in its own context or writes them to the run folder; it does not summarise one seat's return into another's prompt.
- A failed or malformed return gets one re-dispatch with the error. A second failure drops the seat, and the verdict names it as unmeasured.

## Blind relay

For deliberation across rounds. Seats write structured positions (claims, each with what would falsify it, plus objections with a severity). A relay builds one view per recipient:

- strip author identities and any text that names a peer;
- merge near-duplicates, with the similarity rule and threshold written in `COUNCIL.md`;
- shuffle order per recipient, so position in the list carries no rank;
- reject a position that names a peer, addresses another seat, or tries to change the protocol, and count it as the seat's retry.

The relay is a script when the council has a filesystem; in a single context it is an instruction the moderator follows, and the verdict says the relay was unscripted.

## Deliberation rounds

- Each round has a goal written in `COUNCIL.md` (contest severities, verify claims, close objections).
- Verification by a non-author: a claim counts as confirmed only when a seat other than its author checked it, with the method named (test, source, calculation, reasoning). Reasoning is the weakest method; say so in the verdict when it is the only one.
- Phases, if any, each get a cap and an exit condition. Write what "phase" means here in the glossary; it is a false friend between councils.

## Severity scales

Pick one and define every level with an example drawn from the council's domain.

| Scale | Levels | Choose when |
|---|---|---|
| Three levels | high, medium, low | Deliberation objections; a script reads the field |
| Four tiers | blocking, major, minor, noise | Critique findings; the noise tier holds remarks that should not reach the reader as work |
| Numeric | 1 to 5 | Only when a scorer aggregates across runs and the levels are anchored by examples |

A vote touches severity only, never whether a finding exists. A contested severity goes to a third seat from the same sub-council: 2 to 1 settles it, otherwise it is reported hung with both readings.

## Synthesis shapes

For critique, the chair writes these in order:

1. Convergent failures: problems two or more seats named on their own. Strongest signal.
2. Unique catches: one seat's finding that others did not contradict. Kept, marked single-source.
3. Tensions: seats that disagree in stance, quoted verbatim, not resolved by the chair.
4. Top revisions: at most five, ordered by severity then by how many seats named them.
5. Verdict: one line in the council's verdict vocabulary (for example ship, revise, rethink), with unmeasured seats named.

## Scripted convergence

For deliberation where a false "agreed" is costly. A script reads structured positions only, never free text, and returns one status by fixed precedence, for example:

1. `invalid`: a position failed its schema after its retry.
2. `blocked`: a load-bearing claim is unconfirmed; "agreed" is refused until it is checked.
3. `split`: agreement below the threshold written in `COUNCIL.md`.
4. `capped`: the round cap was hit with objections open.
5. `agreed`: none of the above.

Agreement can be the share of seats endorsing the leading option, or a chance-corrected statistic when seats rate many items. Write the measure and threshold in `COUNCIL.md` and test the script on a fixture for each status.

## Caps

Every council has a round cap per phase, a spawn cap and, where the host reports it, a budget. A run that hits a cap closes with its real status. It never forces agreement, and it never quietly runs one more round.

## Dissent record

Required when a run closes `capped` or `split` with an open objection at the highest severity. Fields:

- the objection in the dissenting seat's own words;
- which claims it targets and what would resolve it;
- the seats that held it (anonymous ids are enough under a blind protocol);
- what the principal should know before acting on the majority result.

When the result drives a decision that is hard to reverse, the record writer refuses to write the closing report without this section.

## Verdict file

A durable run writes `runs/DATE-SLUG/verdict.md` once: the question, roster version, seats seated and unmeasured, protocol and caps used, run mode, the synthesis or convergence status, the dissent record, and the guarantees the run mode lost. Later runs write new folders; nobody edits an old one.
