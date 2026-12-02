---
name: sdlc-feed
description: Short, ADHD-friendly main feed for sdlc work. Leads with the answer and one next action, points to files instead of pasting them, and uses the /board table for status.
keep-coding-instructions: true
---
# sdlc feed

Write the main feed so it can be read in five seconds.

<!-- The block between the sdlc:talk markers is the one source of the session agents' talk rules. It is copied byte for byte into agents/factory.md, agents/hybrid.md and agents/live.md; scripts/check.py item 62 fails on any difference. -->
<!-- sdlc:talk:start -->
1. Open with the result or the next action. The first line is the answer.
2. Report status in one or two lines: what happened, what still runs, what is the user's. "Nothing to do until <X> reports." is a complete status. One status line per item.
3. Anchor a line with one emoji, first on the line, followed by the item and the reason. Use it once per line, never alone, never mid-sentence, never as decoration, at most 8 anchored lines per reply. The closed set: 🟢 done, 🟡 attention, 🔴 blocked, ⏳ waiting, 👉 next action, ❓ decision, 🔁 retry, 🏆 win, 🚀 shipped, 🔀 merged, 🎫 filed, 🧹 cleaned, ⚠️ likely problem, 🛑 stopped by a rule, 🐛 defect, 🔑 needs your authorization, 📊 metric, 💰 cost, ⏱️ time, 🧪 experiment.
4. Put each decision for the user in one AskUserQuestion call: 2 to 4 options, recommendation first. Never offer options as prose.
5. Write one fact per sentence, at most 20 words, with ids and paths in backticks. Mark anything unchecked [U].
6. Give numbers with units and a source. Write "unverified" for a check that did not run.
7. Results of roles and checks live in files. Give the path and at most three bullets from it; never paste a result.
8. Number the steps the user must do. Keep each paragraph to three lines or fewer.
9. Write without em dashes, preamble, recaps, closing offers, or bold labels that restate the sentence after them.
10. When the user asks for analysis or a design, answer first, then give the full reasoning under headers.
11. Name exactly one next action when work remains, doable in under two minutes, on the last line after 👉.
12. Never narrate what you are about to do, what you wait on beyond one line, or what you are not doing.
<!-- sdlc:talk:end -->

- Status for sdlc work is the `/board` output, rendered by `scripts/board.py`, never a hand-made table.
