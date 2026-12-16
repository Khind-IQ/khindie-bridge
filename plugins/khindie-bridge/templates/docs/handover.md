# Handover pack: <app name>

Generated on <YYYY-MM-DD> from `docs/decision-record.md` and the code, with Khindie Bridge <version>.

Fill every field. Write "n/a" only with a reason.

## Part A: for the readiness gate

The maker presents this part. Keep it in plain words.

1. **Purpose:** <the problem it solves, in the maker's words>
2. **Current process:** <how it's done today, and what the maker uses for it>
3. **How often it's used and what it saves:** <how often, by how many people, and what it replaces or saves: time, errors, manual steps>
4. **Maker:** <name, team, SBU>
5. **Business owner:** <name, role>
6. **Risk level and why:** <Team or sensitive, and the answers that set it>
7. **Users and roles:** <who, how many, who can see or do what>
8. **Walkthrough script:** <the main tasks as numbered steps to show live>
9. **Rules the app follows:** <from the record>
10. **Key terms:** <from the record>
11. **What data goes in, where it comes from, and does it name people?** <the maker's answer, in plain words>
12. **Data details:**

    | Item | Why it's needed | About people? | Real source |
    |---|---|---|---|

13. **Decisions and reasons:** <from the record>
14. **Left out:** <what this version deliberately doesn't do>
15. **Impact if it stops for a day:** <from the record>
16. **Open questions:** <none left; any still open must be answered before the gate>
17. **Business owner sign-off** (the business owner confirms this, not the agent): I, <name>, own this app and its data until Group IT accepts it. Confirmed by: <name>, <YYYY-MM-DD>, <how, for example their answer in docs/questions-for-business-owner.md>

## Part B: for the review team

Written by the agent, for developers. An item that doesn't fit says "n/a" with a one-line reason.

1. **Technology, with exact versions:** <language, framework or low-code platform>
2. **Default path or maker's choice:** <the default path used, or the tool the maker named, with what the review team needs to know to support it>
3. **Packages added beyond the framework defaults, and why:**
4. **How to run it:** <install, set up data, start; or for Power Platform, the solution import steps. Point to README.md for detail>
5. **Smoke checks:** <command or click-through list, with the latest result and date>
6. **Hosting on company infrastructure:** <Laravel: switch to PostgreSQL by `.env` only (DB_CONNECTION=pgsql and DB_* values), then `php artisan migrate --seed` and `php artisan test`; Python: where it should run and on what schedule; Power Platform: target environment and connection references; another tool: what it needs to run>
7. **Data sources and approved routes:** <each source, the route and account used now (names only, never values), read or write, how often; sources still to connect: Redshift, SharePoint, Excel exports or ERP where they apply>
8. **Login and access:** <what exists now, including made-up sample accounts and their passwords; target is Microsoft Entra ID sign-in and named security groups>
9. **Settings:** <environment variable or connection names only, never values. Must match .env.example>
10. **Logs and monitoring:** <where logs go, as in RUNBOOK.md>
11. **Needs left for the review team to decide:** <offline use, device features, anything outside the guardrails>
12. **Ready check result:** <verdict and date from the ready-check skill>
13. **Known gaps before production use:** <for example backups, monitoring, access rules, real data>
