---
name: handover
description: Hands a Team or sensitive app, script, automation or Power Platform solution over to Group IT for the readiness gate. Gets the business owner's sign-off through a questionnaire, fills docs/handover.md (part A for the gate in plain words, part B for developers), makes the handover zip without secrets, data or dependencies, and tells the maker how to book the gate with KC. Use when the maker wants their app hosted, shared with their team or supported by IT, or asks about the readiness gate.
---

# Handover to Group IT

Plugin root: `${CLAUDE_PLUGIN_ROOT}`. Company values, including how to book the readiness gate, are in
`${CLAUDE_PLUGIN_ROOT}/company/settings.md`.

Personal apps don't need a handover until the maker wants others to use them. Then change the risk
level to Team or sensitive and log why, settle the Team or sensitive branches of the interview (the
business owner and the impact if it stops), and continue here.

1. **Ready check first.** Run the ready-check skill. Don't continue while anything FAILs.
2. **Open questions.** Every open question in `docs/decision-record.md` must be answered.
3. **Business owner sign-off.** Never fill it in yourself. If it isn't recorded, write
   `docs/questions-for-business-owner.md` from `${CLAUDE_PLUGIN_ROOT}/templates/docs/questionnaire.md`
   with the confirmed playback and the sign-off, and ask the maker to send it. When the reply comes
   back, record who confirmed, when and how.
4. **Handover pack.** Fill `docs/handover.md` from `${CLAUDE_PLUGIN_ROOT}/templates/docs/handover.md`,
   using the record, the code, `README.md`, `RUNBOOK.md` and `DATA-INVENTORY.md`. Every field is filled,
   or "n/a" with a reason. Settings are listed by name only, never values. For Power Platform, ask the
   maker to export the solution (managed and unmanaged) into the app folder first. Commit.
5. **Gate check.** Run `sh "${CLAUDE_PLUGIN_ROOT}/scripts/run.sh" ready_check.py <app folder> --gate`.
   On top of the ready check, it needs the Team or sensitive route, a complete handover pack, the
   recorded sign-off, no open questions, everything committed and no secrets anywhere in the git
   history. Fix every FAIL. A secret in the history needs the maker to change it and the review team's
   help to clean the history.
6. **Zip.** Tell the maker what the zip will hold: the app with its git history, without `.env`, keys,
   databases, logs, imported files, `vendor/` or `node_modules/`. Only after their explicit yes, set the
   record's status to Handed over, log the date, commit, then run
   `sh "${CLAUDE_PLUGIN_ROOT}/scripts/run.sh" make_handover_zip.py <app folder>`.
   It runs the gate check again and refuses to make the zip on any FAIL or secret. If it refuses, set the
   status back to Checked, fix the cause and try again.
7. **Book the gate.** Tell the maker where the zip is and to send it on Microsoft Teams as the company
   settings describe, with the app's name and its business owner. Never send it yourself, and never
   push the app anywhere.

If the review team returns the app, add each reason to the record's review feedback, set the status to
Returned, fix it, run the ready check again, update the handover pack, and make a new zip with the
maker's yes.
