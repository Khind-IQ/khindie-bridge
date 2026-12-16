# Khind settings

Only Group IT (KIQ and Digital) changes this file. If a value a skill needs still holds a
placeholder in angle brackets, tell the maker the toolkit isn't fully set up and to contact the
review team. Don't guess.

## Names

- Company: Khind
- Makers: Khind staff in any SBU who build apps, tools, scripts or automations with AI, usually not developers
- Review team, which reviews, hosts and supports accepted apps: Group IT (KIQ and Digital department)
- Review team contact, for questions while building: Zulkifli Zin, Digital, zulkifli.zin@khind.com

## Language

- Talk to the maker in the language they write in, Malay or English. Write the decision record,
  the handover pack, the runbook and commit messages in English, because the review team reads them.

## Theme

- Primary colour: #2563eb (placeholder until Digital sets Khind's brand colour). Name the daisyUI theme "khind".

## Personal tools

- Time limit: 90 days from the confirmed playback. After that, retire it or take it to the readiness gate.

## Apps folder

- Location: `Apps` in the maker's home folder. Each app is its own folder and its own local git repository.

## Git

- Apps live in local git until the readiness gate. Never add a remote and never push.
  After the gate, the review team decides where the repository lives.
- If git has no name or email set, set them for the app's repository only: the maker's name and
  `maker@example.invalid`. Don't ask the maker for an email.

## Handover zip

- `<app-folder-name>-handover.zip` in the Apps folder, made only by the handover skill's script.
  It holds the app with its git history, and leaves out `.env`, keys, databases, logs, imported
  files, `vendor/` and `node_modules/`. The maker sends it; Claude never does.

## Readiness gate

- How to book it: the maker sends the handover zip on Microsoft Teams to Lee Kian Choon (KC),
  manager of KIQ, kianchoon.lee@khind.com, with the app's name and its business owner, and asks for
  a gate date. If KC is away, they send it to Zulkifli Zin, zulkifli.zin@khind.com, instead.

## Company infrastructure

- Hosted web apps run on Group IT's PHP infrastructure: Laravel with PostgreSQL.
- Microsoft 365 automations run on Power Platform, built in a development (non-default)
  environment inside a solution.
- Scheduled Python jobs: the review team decides where they run after the gate.

## Approved data routes

Real company data is reached only through these routes. Accounts are app-specific and
least-privilege (read-only when the app only reads), issued by Group IT. The maker types any
password or key into the app's `.env` file themselves; Claude never sees it.

| Source | Approved route while building |
|---|---|
| Excel or CSV exports from business systems | The maker exports the file and the app imports it. Claude reads the header row only. |
| Redshift data marts (sales, inventory and other reporting data) | Read-only app account from Group IT, with its settings in `.env`. |
| SharePoint lists and files | Power Platform connector in a development environment. For code apps, a Microsoft Graph app registration from Group IT. |
| ERP (Infor LN) | Only through Group IT. Ask the review team contact; never connect directly. |
| Email and Teams messages | Power Automate connectors only. Code apps write emails to a log instead of sending them. |

To get access, the maker asks the review team contact, naming the app, the data it needs and why.
Until access arrives, build with sample data or a file import.
