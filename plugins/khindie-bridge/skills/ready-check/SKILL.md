---
name: ready-check
description: Checks an app, script, automation or flow before anyone else uses it, before it's handed to Group IT, or when the maker asks whether it's safe or finished. Runs the smoke checks and the automated referee check (secrets, personal data, git, documents, settings, logging, dependencies, smoke checks, Prototype badge), reviews the code against the company rules, has the maker try each main task, records the result and gives a READY or NOT READY verdict.
---

# Ready check (the referee)

Plugin root: `${CLAUDE_PLUGIN_ROOT}`. Work from the app's folder, or pass its path to the scripts.

1. **Smoke checks.** Run them fresh and read the result: `php artisan test`, `node --test` or
   `python -m unittest`, or for websites and flows, the click-through list (see "Smoke checks" in the
   khindie-bridge skill's `references/build.md`). Tell the maker in plain words which tasks passed.
2. **Automated check.** Run
   `sh "${CLAUDE_PLUGIN_ROOT}/scripts/run.sh" ready_check.py <app folder>`.
   It prints a PASS / WARN / FAIL table and a verdict, and never prints secret values.
3. **Review what a script can't judge**, against the build-safely rules and the khindie-bridge
   guardrails. Look for:
   - sample data that isn't clearly made up, or any sign you read real records
   - SQL or commands built by joining user input
   - pages or endpoints without sign-in when others will use the app, or permission checks only in the UI
   - company data sent anywhere other than an approved route, or to personal locations
   - personal data written to logs, exports or test fixtures
   - admin or personal accounts used by the app
   - debug mode or verbose errors switched on
   - the UI standard: Prototype badge, empty and success messages, phone width, and for phone use,
     that the browser offers to install the app

   For Power Platform, review the solution export or the maker's description: connections versus
   pasted keys, secure inputs and outputs, DLP connectors, sharing, and error handling scopes.
4. **Fix** what you can with the maker's agreement: missing README, RUNBOOK or DATA-INVENTORY sections
   from what the code shows, missing settings in `.env.example`, logging, smoke checks. Never move a
   real secret into any file to fix a finding; if one leaked, tell the maker to change it. Commit, then
   run the automated check again.
5. **Maker's click-through.** Start the app (see "Running the app" in `references/build.md`), give the
   maker the link and ask them to try each main task. Note what they say.
6. **Record** the date, the smoke-check result, the verdict and the maker's click-through in the
   record's Checks table. Set the status to Checked when nothing FAILs. Commit.
7. **Report** in this shape:
   - Verdict first: READY, READY WITH WARNINGS, or NOT READY.
   - Each remaining FAIL, one line each, with what to do.
   - Warnings in one short list.
   - The next step: for a Team or sensitive app, the handover skill; for a Personal app, its expiry date.

`ready_check.py --gate` adds the readiness-gate rules. The handover skill uses it.
