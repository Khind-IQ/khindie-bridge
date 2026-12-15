# Handover pack: <app name>

Generated on <YYYY-MM-DD> from `docs/decision-record.md` and the code, with khindie-bridge <version>.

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
17. **Business owner sign-off** (the business owner confirms this, not the agent): I, <name>, own this app and its data until <review team> accepts it. Confirmed by: <name>, <YYYY-MM-DD>, <how, for example their answer in docs/questions-for-business-owner.md>

## Part B: for the review team

Written by the agent, for developers. An item that doesn't fit the app type says "n/a" with a one-line reason.

1. **App type and stack, with exact versions:**
2. **Deviations from the khindie-bridge standard:** <expected: none; otherwise what and why>
3. **Packages added beyond the framework defaults, and why:**
4. **How to run it:** <web app: install, set up the database, load sample data, start; website: open `index.html` in a browser; PC program: `npm install`, then `npm start`>
5. **Smoke checks:** <web app: `php artisan test`; PC program: `node --test`; website: the click-through list. Add the latest result and its date>
6. **Switch to PostgreSQL** (web apps): set `DB_CONNECTION=pgsql` and the `DB_HOST`, `DB_PORT`, `DB_DATABASE`, `DB_USERNAME` and `DB_PASSWORD` values in `.env`, then run `php artisan migrate --seed` and `php artisan test`. No code changes are needed. <website or PC program: n/a, for example "data stays in the browser" or "data stays on the PC">
7. **Data sources and integrations to connect:** <system, data, direction and frequency for each, naming the Khind source where it applies: Redshift data marts, SharePoint, or an Excel export from a business system; the prototype uses sample data or file imports instead>
8. **Login** (web apps): <what exists now, including made-up sample accounts and their passwords; replace it with Laravel Socialite + Microsoft (Entra ID) sign-in. Website or PC program: n/a, for example "a single-user tool with no login">
9. **Settings:** <environment variable names only, never values>
10. **Needs left for the review team to decide:** <offline use or device features the maker needs, such as camera scanning, GPS or notifications; "none" if there are none>
11. **Website note:** Built with CDN Tailwind for prototyping; rebuild with a proper build step before hosting. <other app types: n/a, not a website>
12. **Check results:** <the date and result of each check>
13. **Known gaps before production use:** <for example backups, monitoring, access rules, real data>
