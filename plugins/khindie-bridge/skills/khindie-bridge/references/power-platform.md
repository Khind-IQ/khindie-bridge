# Microsoft 365 flow: Power Automate and Power Apps

Power Platform apps are built in the browser, so you guide the maker step by step and keep the
records; you don't click in Power Platform yourself. The app folder holds the documents and the
solution exports. Copy `templates/power-platform/docs/power-platform.md` from the plugin root into the
app's `docs/` folder and keep it current.

## How to guide the maker

- Give one step at a time, in plain words, naming the exact menu, button or field. Wait for the maker
  to say it's done, or to paste a screenshot, before the next step.
- Write expressions and formulas for them to paste, one at a time, and say where each goes.
- After each finished step, record it in `docs/power-platform.md` and commit.
- If the maker hits a licence, connector or environment they can't use, stop and tell them to ask
  Group IT. Don't look for a way round it.

## Environments and solutions

- Build in a development environment, never the Default environment. If the maker has none, they ask
  Group IT for one.
- Put every app, flow, connection reference and environment variable inside one solution, so the whole
  thing can be exported, reviewed and redeployed.
- Use connection references and environment variables for anything that changes between environments
  (site URLs, list names, email addresses).

## Secrets and connections

- Never put API keys, passwords or tokens into a flow action, an HTTP header, a variable, a Compose step
  or a Power Fx formula. They show in run history and exports.
- Use connections, signed in through the connector, for Microsoft 365, SharePoint, Dataverse and other
  services.
- For a custom API key, use a custom connector with the key stored in the connection, or an environment
  variable of type Secret backed by Azure Key Vault, set up with Group IT.
- Turn on Secure inputs and Secure outputs in the settings of any action that handles credentials or
  personal data, so values are hidden in run history.

## Approved connectors and data

- Use only connectors the company's Data Loss Prevention (DLP) policy allows. If one is blocked, ask
  Group IT rather than looking for another route.
- Keep company data in company systems (SharePoint, Dataverse, company SQL). Never send it to personal
  email, personal OneDrive, consumer services or unapproved HTTP endpoints.
- While building, point the flow at a test list or test site with made-up rows, not the real one.
- Share apps and flows with named security groups, not everyone. Give each flow a co-owner from the
  team, and use a service account for production connections when Group IT provides one.

## Error handling and logging

- Wrap the flow's steps in Scope actions (Try and Catch) and set "Configure run after" on the Catch
  scope to "has failed" and "has timed out". In Catch, notify the owner and write the error (flow name,
  run id, step, message) to a log list or table.
- Record where to find run history and the log list in `RUNBOOK.md`.

## Checks and handover

- Smoke checks are a numbered click-through list: trigger each main task with made-up data and check
  the result and the run history.
- Before the ready check, ask the maker to export the solution (managed and unmanaged) into the app
  folder, then commit the exports.
- `README.md` names the solution, environments, connection references, environment variables, owners
  and the security groups it's shared with. `RUNBOOK.md` covers how to check it runs, run history,
  common failures (expired connections, throttling, changed list columns), how to resubmit a failed
  run and escalation. `DATA-INVENTORY.md` lists every list, table and connector it touches.
