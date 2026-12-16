# Interview

Grill the maker until you both share one picture of the app. Most apps that disappoint come from a misunderstanding nobody noticed, and the maker can't correct one they can't see. So surface every decision that shapes the app, and settle it with them before building.

Map the conversation as a design tree: each decision opens the decisions that depend on it. "Managers approve claims" opens "What happens when the manager is away?" Write each settled answer into the app's `docs/decision-record.md` as soon as you have it, so nothing is asked twice and an interrupted interview picks up where it stopped.

## Who answers what

- **What the maker has already said is settled**, in their first request or in the record. Write it down and build the tree on it instead of asking again.
- **Facts are yours to find.** Look them up instead of asking: the company settings, the apps already in the Apps folder, the maker's name if git or their account already shows it, and the headings of a file they point you to (the header row only).
- **Technical choices:** if the maker names a tool, framework or language they want, use it and log that they chose it. If they have no preference, choose silently from the default paths in `SKILL.md`. Either way, keep technical questions out of the tree.
- **Business decisions are the maker's.** Put each one to them with your suggestion, except the questions below that need their own words.
- **Decisions the maker can't make** belong to someone else, such as their manager, HR or the data team. See "Questions for someone else".

## The three core questions

The problem the app solves, who will use it, and the main things they'll do in it must come from the maker in their own words, because a suggestion waved through would hide the misunderstanding the interview is there to catch.

- Ask these three openly, with no suggestion.
- Count one as answered only if the maker described it in their own words, in their first request or in a reply.
- "Yes to all" doesn't answer these three, or the value question below: if the maker replies that way, ask them again and ask for their own words.
- If the maker doesn't know one of them, help them think it through with an open follow-up question, not a suggestion.

## Rounds

Work the tree in rounds. Each round asks the frontier: the open decisions whose earlier decisions are already settled, so nothing you ask depends on an answer you haven't heard yet. A question that depends on another question in the same round waits for the next round.

- Ask at most 5 questions per round. Number them, and keep each to a sentence or two in the maker's words.
- Give your suggestion for every question except the three core questions and the value question (how often it's used and what it saves), worded so that "yes" accepts it.
- Tell them they can reply "yes to all" for the suggestions, answer by number, or say "I don't know".
- When they say "I don't know" to a question with a suggestion, decide whether someone else should answer it (see "Questions for someone else"). If not, explain your suggestion in a sentence and ask whether they're happy with it. Once they are, it counts as an accepted suggestion.
- After each round, update the record, work out the new frontier and ask the next round.

The first round asks whichever core questions are still open, and asks the maker to show you whatever they use for this today: the Excel sheet, form, email or paper template.

- Read only its headings, labels or column names, never the rows or filled-in values.
- If you can't open it that way, ask the maker to copy just the headings for you.
- Record what it is and its headings under the current-process answer, or record that nothing exists.

Use this format for questions with a suggestion:

> **1. Should people see each other's claims?**
> My suggestion: no, only their own, and managers see their team's.
>
> **2. What happens after a manager approves a claim?**
> My suggestion: finance sees it and marks it paid.

Open the interview with one sentence: you'll ask a few short rounds of questions, some in their own words and the rest with your suggestion so they can just say yes, then build a first version they can try, and they won't need to make any technical choices unless they want a particular tool.

Once the app has a name, usually after the first round, create its folder with `new_app.py`, as "Where apps live" in `SKILL.md` describes.

## Required branches

These set the risk level, the build and the handover pack, so the interview can't finish until each one is settled or waiting on someone else.

| Branch | Sets |
|---|---|
| The problem the app solves, how it's done today, and what the maker uses for it today, with its headings | Purpose and current process |
| How often it will be used, by how many people, and what it replaces or saves (time, errors, manual steps) | Whether it's worth building; the handover pack |
| Where the information comes from, whether the maker already has it, and whether it needs an approved route (company settings) | Risk level; forms, a CSV/Excel import or an approved route; sources to connect later |
| Who will use it (just the maker, their team, other teams, or people outside the company), how many, and who sees or does what | Risk level; login and roles |
| The main things people do in it, and which belong in the first version | Screens, smoke checks, walkthrough script, scope |
| The information it keeps or shows, whether any of it is about people, and why each such detail is needed | Data model; risk level; made-up values; the data table |
| Where it's used: on a computer or on phones, and whether it must work offline or use the camera, GPS, notifications or files on the PC | App type; needs left for the review team |
| The maker's name and team | Record and handover |
| For Team or sensitive apps: the business owner, and what happens if the app stops working for a day | The gate and the support need |

Ask how often it's used and what it saves openly too, with no suggestion, because only the maker knows it.

## Growing the tree

Follow the maker's answers into the business rules that change the build: statuses, approvals, who gets told what and when, calculations, deadlines, and what happens when something goes wrong. Grow a branch only when its answer changes the build, the risk level or the handover pack, and keep the tree to business decisions.

- **Test rules with scenarios.** Make up names and a concrete case: "Sam submits a claim on Friday and his manager is away until Wednesday. Should anyone else be able to approve it? My suggestion: no, it waits for the manager." Scenarios are easier to answer than abstract questions, and they bring the edge cases out.
- **Sharpen fuzzy words.** When the maker uses two words for one thing, or one word for two things, suggest one term and add it to the record's terms. Use those terms in every question, every screen and the code.
- **Keep the first version small.** Suggest moving anything the main tasks don't need to "not in this version".

As a guide, a personal calculator or dashboard usually settles in one or two rounds, and a team app with approvals in three to five.

## Questions for someone else

When only someone else can decide, get the answer from them and keep going in the meantime:

1. Ask the maker who can decide, and what they need from that person.
2. Write `docs/questions-for-<role>.md` from `templates/docs/questionnaire.md` in the plugin root, most important question first, and ask the maker to send it.
3. Carry on with your suggestion, listed in the record's open questions as waiting for that person. Every open question must be answered before the readiness gate.
4. When the reply comes back, add the answer to the record. If it changes anything you built on, including the scope, tell the maker, change the app and run the checks again.

For a Team or sensitive app, the business owner's questionnaire (`docs/questions-for-business-owner.md`) carries the confirmed playback and the sign-off. "Done" says when it goes out.

## Changes to an existing app

Interview only the branches the change touches, starting from what the record already says. When the maker describes how the app works, check it against the record and the app; if they disagree, ask which is right. If the change affects a required branch, such as new users or data about people, work out the risk level again.

## App type

If the maker named a tool, use it. Otherwise pick the default path from the table in `SKILL.md`, silently, and use the web app when unsure.

- Website or simple tool when nobody shares data with anyone else, such as a calculator, a form that stays on one computer, or an info page.
- Web app when people share data, log in, approve things or need a dashboard.
- Phone use when people will mainly use it on their phones: build the web app and make it installable on phones.
- If a phone app must work offline or use the camera, GPS or notifications, record that in handover part B for the review team to decide, and don't build it.
- PC program only when it must work offline or open files on the PC.
- Microsoft 365 flow when the work lives in Outlook, Teams or SharePoint (approvals, notifications, SharePoint lists) and the maker can use Power Automate. Ask whether they can open make.powerautomate.com if you don't know.
- Data job when nothing needs a screen: processing files, a scheduled sync or a report.
- Add login when anyone besides the maker will use a web app, and roles when people see or do different things.

## Risk level

There are two routes.

- **Team or sensitive** if any of these is true:
  - anyone besides the maker will use it or rely on it;
  - it needs data the maker doesn't already have, for example from the data team or a system they can't access;
  - any of its information is about people.
- **Personal** otherwise. It stays with the maker and expires after the time limit in the company settings, counted from the day the playback is confirmed. Write the expiry date into the record's field table.

How sensitive the data is doesn't change the route. A personal tool may use sensitive data the maker already has, because you build with sample data, never read real rows, and nobody gains access they didn't already have.

When an answer changes the route (for example, "my team will use it too"), tell the maker in one sentence what that means, and add the Team or sensitive branches to the frontier.

## Logging decisions

Log a decision when the review team or someone at the gate would ask "why?": a real trade-off, a scope cut, or a rule that isn't obvious. Record whether the maker decided it or accepted your suggestion. Settled facts and obvious answers only need their place in the record.

## Done

The interview is done when the frontier is empty: every required branch is settled or waiting on someone else, every grown branch is settled or moved to "not in this version", and nothing has been assumed without saying so.

Then play back in under 150 words and ask the maker to confirm. Cover:

- the app's name and what it does, in their words;
- who will use it, the main things they can do, how often, and what it saves;
- the rules and scope cuts that matter most, including suggestions they accepted;
- that it's built with made-up sample data, and real company data is connected only through approved routes;
- any questions still waiting on someone else;
- the risk level and what happens next: a Personal app stays with them until its expiry date, and a Team or sensitive app goes to the readiness gate, where they present it with their business owner;
- who's responsible: the maker for what they build, and for a Team or sensitive app the business owner too, until the review team accepts it.

If they correct something, update the record and play back only what changed. When they confirm, set the record's status to Confirmed and log the date and their confirmation.

For a Team or sensitive app, write the business owner's questionnaire from `templates/docs/questionnaire.md` in the plugin root straight after the maker confirms, with the confirmed playback and the sign-off, and ask the maker to send it before you start building.

Start building without waiting for the business owner's reply; the readiness gate checks it.
