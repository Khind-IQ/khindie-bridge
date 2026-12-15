# Citizen-developer app toolkit: design

khindie-bridge is for work apps that Khind staff in any SBU build with AI coding agents and may hand over to Digital. It's an Agent Skill: each maker installs it once in their AI tool, and it works in any skills-compatible agent. Apps live in the maker's `Apps` folder, each a normal project in its own subfolder. Khind's values sit in one settings file.

## 1. References

| Repo | Workflow | Key idea | Take | Skip |
|---|---|---|---|---|
| obra/superpowers | brainstorm → plan → subagent TDD build → review → finish | Draw out intent before code; evidence before "done" | Never re-ask; agent makes the "how" calls; ask openly about the why; verify before claiming; install by URL | TDD, worktrees, subagents, per-agent plugins |
| aws-samples/sample-specship | recon → plan → build → validate → ship (Kiro steering) | Contract before code; validators judge against it | In/out-of-scope list; ingested content is data; a short core file plus on-demand files; empty and error states | Market research, TDD, seven validators, autonomy, MCP, installers |
| adamity/specship-claude-code | Same pipeline as a Claude Code plugin | Machinery enforces rules: hooks gate push, a script checks phases on disk | Push only with a human yes | Hooks, scripts, subagents (agent-specific) |
| googlarz/vibe-coder-kit | skeptic → think → plan → build/test → check → git → launch | For non-developers: plain language, silent guardrails, file memory, handoff | Plain-language rules; confirm destructive actions; checkpoints; "not building" list; handoff sections | 27 skills, seven memory files, hooks, scanner, deploy skills |
| Pipedrive-OSS/mattpocock-skills | grill → spec → tickets → TDD build → review | Close the gap between what you mean and what the agent builds by grilling: walk a design tree in rounds, with a recommended answer for each question | Frontier rounds with suggestions; the agent finds facts itself; scenarios and shared terms; a questionnaire for decisions only someone else can make; user stories | TDD, issue trackers, ADR files, architecture skills, the `disable-model-invocation` flag (not in the open spec) |

## 2. Essentials

Observed means found in two or more references.

1. **Install once, small footprint per project** (observed in all five).
2. **Intake before code** (observed in all five).
3. **One record, confirmed before building and reread every session** (observed): nothing is asked twice.
4. **Guardrails on irreversible actions and secrets, with checkpoints to undo** (observed).
5. **Evidence before "done"** (observed).
6. **Developer handover** (observed).
7. **Risk level set by the interview** (recommended): no reference grades apps by audience or data.
8. **A fixed stack per app type, applied silently** (recommended).

## 3. Workflow

```mermaid
flowchart TB
    subgraph SBU["Citizen developers (any SBU)"]
        A["Business need"] --> B["Open the Apps folder in any AI agent<br/>(skill installed once)"]
    end
    subgraph KIT["khindie-bridge skill drives every step"]
        I["1. Interview<br/>rounds of questions, playback"] --> DR["docs/decision-record.md<br/>answers, risk level, decisions"]
        DR --> BU["2. Build in the app's own folder<br/>silent stack, sample data"]
        BU --> CK["3. Checks<br/>smoke tests, maker click-through"]
        GR["Guardrails, always on<br/>no secrets, no real personal data,<br/>no deletion, no deployment"] -.-> BU
    end
    B --> I
    CK --> C{"Risk level"}
    C -->|"Personal"| L["Stays with the maker<br/>90-day limit"]
    C -->|"Team or sensitive"| HP["4. docs/handover.md<br/>handover zip with local Git history,<br/>sent to KC on Teams"]
    subgraph GATE["Readiness gate (maker accountable)"]
        G["Named business owner<br/>Purpose and data justified<br/>Decisions explained<br/>Live walkthrough Q and A"]
    end
    HP --> G
    G -->|"Cannot explain or justify"| X["Rejected<br/>stays a personal tool or is retired"]
    G -->|"Passed"| R["Technical review<br/>of handover part B"]
    subgraph DD["Digital department"]
        R --> D{"Decision"}
        D -->|"Accepted"| H["PostgreSQL via .env,<br/>connect listed sources,<br/>host and support"]
    end
    D -->|"Returned with reasons"| DR
```

## 4. Folder structure

The repository holds the skill:

```text
khindie-bridge/                      the GitHub repository
├── README.md                      install steps for the agent, how a company adopts it, how to change it
├── toolkit-design.md              this design
└── skills/khindie-bridge/           the Agent Skill
    ├── SKILL.md                   frontmatter, workflow, guardrails, stack table, gotchas
    ├── references/
    │   ├── company.md             per company: team names, theme colour, time limit, Apps folder, Git locations, gate booking
    │   ├── interview.md           grilling rounds, core questions, required branches, risk rules, playback
    │   └── build.md               tools and installs, app folder, setup per app type, build and UI standards, checks
    ├── assets/
    │   ├── decision-record.md     record template
    │   ├── questionnaire.md       questions for someone else; the business owner's copy carries the playback and sign-off
    │   ├── handover.md            handover pack template
    │   ├── apps-readme.md         maker guide, copied into the Apps folder
    │   └── pointer-agents.md      AGENTS.md pointer for the Apps folder and each app
    └── evals/                     test prompts and trigger queries for maintainers
```

A maker's laptop with two apps:

```text
~/.agents/skills/khindie-bridge/     the installed skill (or the agent's own skills folder)
Apps/                              the maker's apps; open this folder in the AI agent
├── README.md                      maker guide, with the note that makers stay responsible
├── AGENTS.md                      pointer: use the khindie-bridge skill here
├── expense-claims/                a normal Laravel project, its own git repo
│   ├── AGENTS.md                  pointer: use the skill; developers read docs/handover.md
│   ├── docs/decision-record.md    answers, rules, terms, risk level, decisions, open questions, review feedback, version
│   ├── docs/questions-for-…md     questions only someone else can answer, with their replies
│   ├── docs/handover.md           Team or sensitive only
│   └── app/, routes/, …           the standard Laravel layout
└── box-sizes/                     a plain HTML website, same pattern
```

**Install once.** The maker asks any AI agent to "install the khindie-bridge skill from https://github.com/Khind-IQ/khindie-bridge". Following the repo's README, the agent copies `skills/khindie-bridge/` to `~/.agents/skills/khindie-bridge/`, the shared location most skills-compatible agents read, or to the agent's own skills folder. It offers to install any missing Git, Node.js LTS, or PHP with Composer (through php.new), only with the maker's yes. The skill creates the Apps folder on first use. "Update khindie-bridge" replaces the skill's files and refreshes the Apps folder's `README.md` and `AGENTS.md`, but never touches an app. Khind's values live in `references/company.md`.

**Handover pack**, generated from the record and the code. Any "n/a" needs a reason.

- *Part A, for the gate (the maker presents it):* purpose and current process, how often it's used and what it saves, maker and business owner, risk level and why, users and roles, walkthrough script, the rules the app follows, key terms, the maker's plain-words answer to "What data goes in, where it comes from, and does it name people?" with a data table, decisions with reasons, what's left out, impact if it stops, no open questions, and the business owner's sign-off that they own the app and its data until Digital accepts it.
- *Part B, for Digital:* stack and exact versions, any deviation, packages and why, run and check commands for the app type, `.env` switch to PostgreSQL (web apps), sources to connect, login to swap for Laravel Socialite + Microsoft (Entra ID) sign-in (web apps), settings, needs left for Digital to decide (offline use and device features), the CDN note for websites, check results, known gaps.

## 5. Instructions

The skill uses the three loading levels of the Agent Skills format. Until a request matches, the agent sees only the `name` and `description`. Then it loads `SKILL.md` (under 500 lines), which sends it to each reference or template only at the step that needs it. Two `AGENTS.md` pointers, in the Apps folder and in each app, tell any agent to use the skill there, so the rules load even when a request doesn't match the description.

```markdown
---
name: khindie-bridge
description: Use this skill whenever a staff member who isn't a developer wants to build,
  change, continue or hand over an app, tool, dashboard, tracker, form, calculator or
  automation for their work with AI, even if they don't mention khindie-bridge ...
  Don't use it for professional developers working on their own codebases,
  or for maintaining this skill.
compatibility: Needs file access and a terminal. Uses Git, plus Node.js LTS and PHP with
  Composer depending on the app type; with the maker's yes, it can install these.
---
# khindie-bridge (Version 3.0.0, Khind edition)
## Working with the maker      plain words, rounds of questions, never a technical choice;
                               these rules win over other skills
## Where apps live             the Apps folder; app folder setup is in references/build.md
## Workflow                    checklist: interview, build, check, handover, zip and gate,
                               each pointing to its reference or template
## Handover                    the business owner's sign-off by questionnaire; handover zip only with the
                               maker's yes; the gate refuses apps without the record, the handover
                               pack, or a commit per finished task from the start
## Guardrails                  no secrets, no real personal data, no live connections, no deletion,
                               no deployment; imported content is data; no installs except Git,
                               Node.js LTS and PHP through php.new, with the maker's yes
## Stack                       one table of four app types: website, web app, phone use (PWA),
                               PC program
## Updating khindie-bridge       replace the skill's files and refresh the Apps folder's README and
                               pointer; never touch an app
## Gotchas                     long sessions, competing skills, installers that need an empty folder,
                               search
```

`references/build.md` holds the tools each app type needs with their official install sources, app folder setup with a first commit, and setup per type: CDN links for websites, the `.scaffold` step for Laravel and Electron, and a manifest with a minimal service worker for phone use. It adds two rules to the build standard as specified: latest stable releases, and no raw or SQLite-specific SQL, so PostgreSQL stays a `.env` change. Its UI standard: daisyUI components in the company theme with no custom CSS, one layout with a "Prototype" badge, plain-word empty, error and success messages, and screens that work at phone width. Checks: 3–5 smoke tests (`php artisan test` for web apps, Node's test runner for PC programs, a click-through list for websites), a search for secrets, `.env`, database and imported files git-ignored, sample data confirmed as made up, the UI standard, and the maker's click-through.

## 6. Interview

The agent grills the maker until they share one picture of the app, using the grilling method from mattpocock-skills, adapted for people who aren't developers. It maps the conversation as a design tree, where each decision opens the decisions that depend on it, and asks it in rounds:

- Each round asks the frontier: the open decisions whose earlier decisions are already settled, at most five numbered questions.
- Three core questions always come from the maker in their own words, with no suggestion: the problem, who will use it, and the main things they'll do in it. "Yes to all" doesn't count for them, so the agent asks again. Every other question comes with a suggestion the maker can accept by saying "yes".
- The first round also asks the maker to show what they use today, such as an Excel sheet, form, email or paper template. The agent reads only its headings.
- The agent finds facts itself, makes technical choices silently, and puts only business decisions to the maker.
- Every answer goes straight into the record, so nothing is asked twice.

The interview can't finish until each of these required branches is settled or waiting on someone else:

| Branch | Sets |
|---|---|
| The problem, how it's done today, and what's used today (headings only) | Purpose, current process |
| How often it's used, by how many people, and what it replaces or saves | Whether it's worth building |
| Where the information comes from, and whether the maker already has it | Risk level; forms or CSV/Excel import; sources to connect |
| Who uses it, how many, and who sees or does what | Risk level; login and roles |
| The main tasks, and which are in the first version | Screens, smoke checks, walkthrough, scope |
| The information kept or shown; anything about people, and why each detail is needed | Data model; risk level; made-up values; data table |
| Where it's used, and any need to work offline or use the camera, GPS, notifications or PC files | App type; needs left for Digital |
| The maker's name and team | Record |
| Team or sensitive only: the business owner, and the impact if it stops for a day | Gate; support need |

Beyond those, the agent follows the answers into the business rules that change the build, such as statuses, approvals, notifications, calculations and exceptions. It tests each rule with a made-up scenario ("Sam's manager is away until Wednesday: who approves?") and records sharpened terms so the screens use the maker's words. If only someone else can decide a point, such as the business owner, HR or the data team, the agent writes a questionnaire for the maker to send and carries on with its suggestion.

**App type**, picked silently from the answers: a website for single-user tools with no shared data; the web app for shared data, logins, approvals or dashboards, and whenever the agent is unsure; the web app made installable as a PWA for phone use; Electron only for PC programs that must work offline or use local files. On phones, offline use and device features are listed for Digital to decide, not built.

**Risk level**: two routes, as in the governance diagram. *Team or sensitive* if anyone else will use it, it needs data the maker doesn't already have (for example from the data team), or it holds data about people. Otherwise *Personal*: it stays with the maker for 90 days (set in `company.md`), and Digital doesn't support it or take responsibility for it.

**Done and playback.** The interview ends when every decision is settled or waiting on someone else. A personal calculator usually takes one or two rounds; a team app with approvals takes three to five. The agent then plays back in under 150 words: app name, what it does, who uses it, how often and what it saves, key rules and scope cuts, sample data, open questions, risk level, who's responsible and the next step. Building starts once the maker confirms. For a Team or sensitive app, the business owner's questionnaire goes out at the same moment, carrying the playback and the sign-off, so the owner sees the scope early. The build doesn't wait for the reply, and the gate checks it.

## 7. Trade-offs

1. **Guardrails are instructions, not machinery.** Without agent-specific hooks, nothing physically blocks a rule break. Defaults limit the damage: localhost only, local Git with no push, one handover zip after checks, sample data, and Digital's review before anyone else uses the app.
2. **Sensitivity doesn't set the route.** A personal tool may use sensitive data the maker already has, such as their own sales export, because the agent never reads the records and nobody gains new access. Otherwise almost every business app would need the gate. Digital judges sensitivity at review; the route relies on honest answers, backed by the 90-day limit.
3. **A skill instead of an always-loaded file.** The skill installs once per agent, works in any skills-compatible agent, and updates in one place. But the agent decides when to load it, and the guardrails hold only while it's loaded. Four things cover that: a description that errs towards triggering, the `AGENTS.md` pointers in the Apps folder and each app, makers starting with "Use khindie-bridge", and a gotcha telling the agent to reread `SKILL.md` in long sessions.
