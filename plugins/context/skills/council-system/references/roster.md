# Roster and seats

Load when writing or checking a roster or a persona file, or when changing who sits on the council. The roster is data: a run reads it and dispatches from it, and nobody improvises a seat at convene time.

## Roster file contract

One JSON file, read by scripts and by the moderator. Start from [the template](../templates/roster.json).

| Field | Where | Meaning |
|---|---|---|
| `council` | top | Id of the council this roster belongs to; matches `COUNCIL.md` |
| `version` | top | Bumped on every seat change, so a run record can name the roster it used |
| `seats[]` | top | One row per seat, active or not |
| `seats[].id` | row | Stable kebab-case id; never reused after retirement |
| `seats[].name` | row | Display name used in verdicts; never shown to peers under a blind protocol |
| `seats[].kind` | row | `lens` (critique) or `stance` (deliberation) |
| `seats[].focus` | row | One sentence: what this seat looks for or argues |
| `seats[].persona` | row | Path to the persona file, relative to the roster |
| `seats[].status` | row | `active`, `vacant` or `retired` |
| `seats[].since`, `seats[].retired` | row | Dates; `retired` also takes `reason` |
| `subcouncils[]` | top | `id`, `lead` (a seat id), `seats` (seat ids) |
| `groups[]` | top | `id`, `purpose`, `seats` (seat ids); a group may cross sub-councils |

A vacant row has an id, a focus and no persona file yet. It shows a coverage gap in every verdict ("no seat covered X") and is never dispatched.

## Persona file contract

`seats/SEAT-ID.md`, one per active seat. It is data inlined into the shell agent's prompt, so it holds no tool lists, model names or protocol rules; those live in the shell agent and `COUNCIL.md`.

- Lens or stance in one paragraph: what the seat values and what it distrusts.
- What it checks, as a short list the seat works through.
- What it ignores: the neighbouring lenses it leaves to other seats.
- Evidence rule: every finding quotes or points at the input.
- Two or three example findings at different severities, written against the council's own scale.

## Bijection check

`scripts/check_roster.py ROSTER` exits 1 on any of these, one line per finding with the fix:

1. Every `active` row has a persona file that exists, and every file under `seats/` belongs to exactly one row.
2. Seat ids are unique and match the persona file name.
3. Every seat id named in a sub-council, a group or a lead exists and is `active`.
4. Every sub-council lead sits in that sub-council.
5. No `vacant` or `retired` seat is in a group or sub-council's dispatch list.
6. `kind` matches the council's mode, unless `COUNCIL.md` allows mixed seats.

Negative control: copy the roster, delete one persona file or add an unknown id to a group, and confirm the check fails on the copy.

## Sizing

- Critique: three to five seats per sub-council. Fewer gives no convergence signal; more repeats lenses.
- Deliberation: five or so stances per round, exactly one adversary, and a rule that no two seats share a stance.
- A sub-council lead breaks severity ties inside its sub-council only. Across sub-councils, a tie is reported hung.

## Minting a seat

1. Name the coverage gap the seat fills, with the run or fixture that showed it.
2. Write the persona file from the contract above, in the council's severity scale.
3. Add the row (or fill the vacant row), bump `version`, add the seat to its sub-council and groups.
4. Run the roster check.
5. Run the calibration fixtures for that lens; the new seat should catch its planted defects and stay quiet on the clean control.
6. Record the date and reason in the row's `since` and in the project's change log.

## Retiring a seat

1. Set `status` to `retired` with `retired` and `reason`. Keep the row and the persona file: earlier run records name the seat.
2. Remove the seat from groups and sub-councils; pick a new lead if it led one.
3. Bump `version`, run the roster check and the calibration fixtures for the lenses that remain.
4. If no active seat covers the lens any more, add a `vacant` row so the gap shows.
