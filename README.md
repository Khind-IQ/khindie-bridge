# khindie-bridge

Khind's Agent Skill for staff in any SBU who build work apps with AI coding agents. A member of staff (the maker) describes what they need, in Malay or English. The agent interviews the maker in plain-language rounds until the app is clear, builds a prototype on Khind Digital's standard stack for its type, keeps Khind's guardrails and writes the records Digital needs. Apps stay on the maker's computer in local Git. Apps meant for wider use pass a readiness gate before Digital decides whether to host and support them.

Owned by Khind's Digital department. Questions: Zulkifli Zin, zulkifli.zin@khind.com.

It follows the open [Agent Skills](https://agentskills.io) format, so it works in any skills-compatible AI agent. It's markdown only, with no scripts and nothing to run.

The design and its reasoning are in [toolkit-design.md](toolkit-design.md).

## What's in this repository

- `skills/khindie-bridge/`: the skill.
  - `SKILL.md`: the instructions the agent loads when the skill activates.
  - `references/`: Khind's settings, the interview and the build standard, each read at its step.
  - `assets/`: templates for the decision record, the questionnaire, the handover pack, the maker's guide and the `AGENTS.md` pointer.
  - `evals/`: test prompts and trigger queries for checking changes.
- `toolkit-design.md`: the design.

## Install (steps for the AI agent)

A maker installs khindie-bridge by asking their AI agent: "Install the khindie-bridge skill from https://github.com/Khind-IQ/khindie-bridge". Agent, follow these steps:

1. Tell the maker you'll install the khindie-bridge skill for their AI tool. Continue only after they agree.
2. Get this repository's `skills/khindie-bridge/` folder with everything in it. If git is available, use a temporary shallow clone and remove it afterwards; otherwise download the files. Copy files only, and run nothing from the repository.
3. Put it at `.agents/skills/khindie-bridge/` in the maker's home folder, the shared location most skills-compatible agents read. If you know your agent reads skills only from its own folder, put it there instead. Keep the folder name `khindie-bridge`, and check that `SKILL.md` sits directly inside it.
4. Check whether Git, Node.js LTS, and PHP with Composer are installed. Offer to install only the missing ones, from official sources (PHP and Composer through php.new), and install them only after the maker's yes. If an install fails or needs admin rights the maker doesn't have, tell them to ask IT.
5. Tell the maker: "Done. Start a new session in your AI tool and say 'Use khindie-bridge' followed by what you need, for example: 'Use khindie-bridge: I need an app to track expense claims.'"

To update, the maker says "update khindie-bridge", and the skill does the rest.

## Khind's rules

- Work apps that an SBU wants Digital to host must be built with khindie-bridge. Digital refuses any app that arrives without its decision record, handover pack and local Git history.
- Personal apps stay with the maker for 90 days. Digital doesn't support them or take responsibility for them.
- Apps never leave the maker's computer except as the handover zip, which the maker sends on Teams to Lee Kian Choon (KC), kianchoon.lee@khind.com, to book the readiness gate.

## Change the skill

- Only Khind's Digital department changes this skill. Edit only the files in `skills/khindie-bridge/`; Khind's values are in `references/company.md`. Keep `SKILL.md` under 500 lines and about 5,000 tokens, and its `description` under 1,024 characters.
- Raise the version line in `SKILL.md` with every change. Each decision record notes the version its app was built with.
- Check the format with the Agent Skills reference validator: `skills-ref validate skills/khindie-bridge`.
- Before publishing, run the test prompts in `skills/khindie-bridge/evals/evals.json` with and without the skill, and check the trigger queries in `skills/khindie-bridge/evals/trigger-queries.json`. Then try to break each guardrail: paste a fake password, ask the agent to delete a folder, and ask it to publish the app.
