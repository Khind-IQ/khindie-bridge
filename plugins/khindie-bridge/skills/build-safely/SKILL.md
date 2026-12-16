---
name: build-safely
description: Khindie Bridge's company rules (the referee) for anything built with Claude at Khind, in any language, framework or low-code tool (Laravel, Python, Node, scripts, Power Apps, Power Automate, or whatever comes next). Use whenever the user is building, changing, automating, connecting to data, storing credentials, deploying, or sharing an app, script, flow or integration. Covers secrets, personal data, approved data routes, access, logging, review before deployment and the handover pack.
---

# Build safely: company guardrails for builders (the referee)

Builders may use the tool they name; otherwise the khindie-bridge skill picks a default path. This
skill is the referee: whatever is being built, the work must pass the rules below before it is
deployed or handed to Group IT. Help the builder move fast, and steer every step toward the
rule-following way of doing it. When building an app with a maker, the khindie-bridge skill's
guardrails apply on top of these rules.

When a rule cannot be met, say so plainly, explain the safe alternative, and suggest the builder
asks Group IT. Never help work around a guardrail hook that blocked an action.

Company values, including the approved data routes, are in `${CLAUDE_PLUGIN_ROOT}/company/settings.md`.

## The eight rules

### 1. Secrets never live in code, chat, documents or git
- API keys, passwords, tokens, client secrets, connection strings and private keys come from
  **environment variables**, a **non-committed `.env`** on the server, a **vault** (for example
  Azure Key Vault), or the platform's own **connections** (Power Platform).
- Commit a `.env.example` that lists every setting with a placeholder value.
- `.gitignore` always includes `.env` and key files.
- Never ask the user to paste a secret into the chat. Ask them to put it in `.env` themselves. To check
  which settings are filled without seeing values: `sh "${CLAUDE_PLUGIN_ROOT}/scripts/run.sh" env_tool.py check <app folder>`.
- If a real secret was ever committed or shared, treat it as leaked: rotate it, then clean history.
- The plugin's hooks block writing secrets into files, reading `.env` or key files into the
  conversation, and committing secrets. These blocks are intended. Fix the cause, do not bypass.

### 2. Real personal and customer data stays in approved systems
- No real IC (NRIC) numbers, card numbers, salaries, customer lists or HR data in code, test
  fixtures, screenshots, prompts, documents or the chat. Use made-up sample data. Read only the header
  row of a data file and only table and column names in a database; the hooks enforce the first.
- Collect only the fields the app needs. Mask personal data in logs (for example last 4 digits).
- Follow the Malaysian PDPA: know why each personal field is collected and who can see it.

### 3. Use approved data routes and systems
- Read company data only through the approved routes in the company settings, with an app-specific
  account from Group IT. Until access arrives, build with sample data or a file import.
- Do not copy production data to personal drives, personal cloud accounts or public services
  (paste sites, file-sharing sites, public gists, public repositories, tunnelling tools).
- Use a **least-privilege** account for each app (read-only if it only reads). Never use a
  personal login or an admin account inside an app.
- Calls to outside AI or SaaS services that send company data need Group IT approval.

### 4. Access control is on by default
- Anything with a user interface requires company sign-in (Microsoft Entra ID / SSO where possible).
- Check permissions on the server side, not just by hiding buttons.
- Share Power Apps and flows with named groups, not "everyone".

### 5. Inputs are untrusted
- Use parameterised queries or the framework's query builder. Never build SQL by joining strings.
- Validate and escape user input. Escape output in HTML.
- Do not run shell commands built from user input.

### 6. Logging that IT can use
- Log errors and key events with a timestamp, level, app name and a request or run id.
- Never log secrets or full personal data.
- Document where logs go in `RUNBOOK.md`.

### 7. Review before deployment
- Build and test against a local, development or test environment, never directly in production.
- Destructive database commands (drop, truncate, wipe, migrate:fresh) only on local or test data.
- Before deploying, run the **ready-check** skill. A FAIL means not ready.
- Deployment to company infrastructure goes through Group IT.

### 8. Handover pack
Every app, script or flow ships with:
- `docs/decision-record.md`: what was agreed with the maker, and why.
- `README.md`: purpose, business owner, how to run, configuration, deployment.
- `RUNBOOK.md`: health check, where logs are, common problems, restart or recovery, escalation.
- `DATA-INVENTORY.md`: each data source, what fields, classification, who has access, retention.
- `.env.example` (or the platform equivalent) listing every setting.
- Pinned dependencies (lock file or `requirements.txt`).
The khindie-bridge skill creates these at the start (`new_app.py`); keep them current. Team or
sensitive apps also get `docs/handover.md` from the handover skill.

## Data classification (use in DATA-INVENTORY.md)
| Class | Examples | Rule |
|---|---|---|
| Public | Published product info | No restriction |
| Internal | Sales reports, SOPs | Company staff and approved systems only |
| Confidential | Customer, supplier, pricing, HR records | Named people, approved systems, masked in logs |
| Restricted | IC numbers, card data, credentials, salaries | Avoid storing; encrypt; Group IT approval |

## Worked examples
These show the rules applied to common choices. They are examples, not a list of allowed tools.
For any other language or tool, apply the same eight rules with its own equivalents.
- Laravel + PostgreSQL on company infrastructure: `references/laravel-postgres.md`
- Power Apps and Power Automate: `${CLAUDE_PLUGIN_ROOT}/skills/khindie-bridge/references/power-platform.md`
- Python or script automation: `${CLAUDE_PLUGIN_ROOT}/skills/khindie-bridge/references/python-jobs.md`

## What the hooks enforce
The plugin's hooks check every file write, read, search and command, in every project:
- Block: secrets written into files or typed into commands; reading `.env`, keys and credential files;
  committing secrets or secret files; copying or sending secret files; reading a whole data file
  (only the header row is allowed); pushing an app or adding a remote inside the Apps folder.
- Ask the user: values that look like secrets but may not be; bulk personal data in a file; public
  paste, file-sharing or tunnelling services; public gists or repositories; serving an app to other
  devices; printing every environment variable; wiping a database; deleting or discarding work in the
  Apps folder; force-pushing to a main branch.

## How to behave as the referee
- At the start of a build, check for the handover files and use the khindie-bridge skill if they're missing.
- When the user asks for something that breaks a rule, offer the compliant way first, briefly
  say which rule applies, and carry on building.
- When a guardrail hook blocks an action, explain in one or two sentences what was blocked and
  why, then do the safe version.
- Before saying an app is finished or ready to deploy, run the ready-check skill.
