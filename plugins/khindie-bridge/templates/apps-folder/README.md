# Your Apps folder

This is where your work apps live. You build them with Claude and the Khindie Bridge: you
describe what you need in plain words, Claude asks a few questions, builds a first version and
checks it. You don't have to make technical choices, but if you want a particular tool, say so.
You can write in Malay or English.

The toolkit is for work apps: anything that supports your job, uses company data, or might be
shared or handed to Group IT. Personal projects unrelated to work don't need the full process,
but the safety rules still apply.

## Start a new app

1. Open Claude Code in this Apps folder.
2. Say what you need, for example: "I need an app to track expense claims." You can start with
   "Use khindie-bridge:" to be sure the toolkit's process is used.
3. Answer a few short rounds of questions. The most important ones ask you to describe things in
   your own words: the problem, who will use the app, and what they'll do in it. The rest come
   with a suggestion: say yes to accept it, or say what to change.

Claude may ask to see the spreadsheet, form, email or paper template you use today. It only looks
at the headings, never at what's filled in. If only someone else knows an answer, Claude writes the
questions down for you to send them.

If your computer is missing something the app needs, Claude asks before installing it, and
installs only that. If the install doesn't work, ask IT.

## Continue an app

Open Claude Code in this Apps folder again and say which app, for example: "Let's continue the
expense claims app."

## What Claude won't do, and why

- **Ask for passwords or keys in the chat.** They could leak. When an app needs one, Claude tells
  you which line to fill in the app's settings file (`.env`), and you type it in yourself.
- **Look at real information about people.** It reads only the headings of your files and builds
  with made-up examples.
- **Connect to Khind systems** such as Redshift or SharePoint, except through the routes Group IT
  approved, with an app account Group IT gives you.
- **Upload your app anywhere.** It stays on your computer, with its history saved locally.
- **Delete your files.** It saves a restore point after each step instead.
- **Publish the app.** Apps run only on your computer until the review team accepts them.

The toolkit enforces the most important of these itself: if Claude tries, it's stopped, and you
may be asked to confirm. Approve only what you understand; if unsure, say no and ask Group IT.

## What happens when it's built

- **Personal apps** are used only by you, with data you already have and nothing about people.
  They're for your own use only, for <time limit> from the day you confirm what to build. The
  review team doesn't support personal apps or take responsibility for them. When one expires,
  Claude asks whether to retire it or take it to the readiness gate.
- **Team or sensitive apps** go to the readiness gate. Claude makes a handover zip, and you send it
  on Teams to Lee Kian Choon (KC), kianchoon.lee@khind.com, to book a gate date. With your manager
  as business owner, you explain what the app does, what data it uses and why, and show it
  working. If it passes, Group IT checks it and decides whether to host and support it.

At the readiness gate, an app is turned away if it's missing its decision record (the notes on
what you agreed), its handover pack (the summary for the review team), or the restore points
Claude saves after every finished step, starting from the very first one.

## You stay responsible

The toolkit lowers the risk of building apps with AI, but it doesn't remove it. You're
responsible for what you build, including the suggestions you accept. For a team or sensitive app,
your business owner also owns the app and its data until the review team accepts it.

## Keep the toolkit up to date

Group IT sends a new installer when the toolkit changes. Close Claude Code, run the installer,
then open Claude Code again.
