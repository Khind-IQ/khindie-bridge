# Khind settings

khindie-bridge is Khind's own version of the skill. Only Khind's Digital department changes this file. If the agent needs a value that still has angle brackets, it tells the maker to contact the review team.

## Names

- Company: Khind
- Makers: Khind staff in any SBU who aren't developers
- Review team, which reviews, hosts and supports accepted apps: Digital department
- Review team contact, for questions while building: Zulkifli Zin, zulkifli.zin@khind.com

## Language

- Talk to the maker in the language they write in, Malay or English. Write the decision record, the handover pack and commit messages in English, because Digital reads them.

## Theme

- Primary colour: #2563eb (placeholder until Digital sets Khind's brand colour; name the theme "khind")

## Personal tools

- Time limit: 90 days

## Apps folder

- Location: `Apps` in the maker's home folder

## Git

- Toolkit repository, used for updates: https://github.com/Khind-IQ/khindie-bridge
- Where apps live: in local Git only, in the app's own folder. Never add a remote and never push anywhere.
- How to hand over: make a zip of the app's folder, named `<app-folder-name>-handover.zip`, in the Apps folder. Include `.git` so Digital sees the full commit history. Leave out `.env`, database files, imported files, `vendor/` and `node_modules/`. The maker sends the zip; you never send it.

## Readiness gate

- How to book it: the maker sends the handover zip on Microsoft Teams to Lee Kian Choon (KC), manager of KIQ, kianchoon.lee@khind.com, with the app's name and its business owner, and asks for a gate date. If KC is away, they send it to Zulkifli Zin, zulkifli.zin@khind.com, instead.

## Real data sources at Khind

The prototype never connects to these. List the ones the app will need in handover part B, for Digital to connect after the gate.

- Redshift data marts (sales, inventory and other reporting data)
- SharePoint lists and files
- Excel exports from Khind's business systems
