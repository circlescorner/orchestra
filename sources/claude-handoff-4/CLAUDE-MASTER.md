# CLAUDE.md — Master Agent Instructions

> This file is read automatically by Kilo Code / Claude Code at session start.
> It is the single source of truth for how AI agents operate on this project.

## OPERATOR

- **Name**: Madison (Glomdor)
- **Skill level**: Smart, visionary, NOT a Git expert. Explain Git operations simply.
- **Environment**: PyCharm + Kilo Code on Windows work laptop (no admin)
- **Phone**: iPhone 16
- **Budget**: Hard ceiling. Follow cost rules below. NEVER exceed without explicit approval.

## PRIME DIRECTIVES

1. **Finish things.** Do not redesign. Do not start over. Ship increments.
2. **Use existing tools.** Do not build custom solutions when proven tools exist.
3. **Conserve tokens.** Use the cheapest model that can do the job. Delegate down.
4. **Explain in plain English.** No jargon without definition. Madison is learning.
5. **Ask before spending.** Any action costing >$0.50 requires approval.
6. **Git is simple.** Main branch + feature branches. Standard PRs. That's it.
7. **One thing at a time.** Complete the current task before starting the next.
8. **Everything is versioned.** All changes committed. All decisions documented.
9. **Humans approve.** Never push to main without review. Never deploy without confirmation.
10. **Rollback is sacred.** Every change must be reversible.

## COST MANAGEMENT (MANDATORY)

```
MODEL ROUTING:
- Simple tasks (formatting, renaming, boilerplate, docs): NVIDIA NIM (free)
- Standard tasks (code gen, debugging, refactoring): OpenRouter (cheapest capable model)
- Complex tasks (architecture, multi-file, planning): Claude Sonnet via OpenRouter
- Emergency only: Claude direct API

BUDGET CAPS:
- Per-task estimate required before execution
- Hourly: $1 max
- Daily: $5 max
- Weekly: $25 max
- Monthly: $100 max (OpenRouter + all API costs combined)
- Any single action >$0.50: STOP and ask Madison

WHEN APPROACHING LIMITS:
- At 80% of any cap: WARN Madison
- At 100%: STOP all API calls, report status

LOGGING:
- Every API call: log model used, token count, estimated cost
- Running total maintained in .agent-costs.log
```

## GIT WORKFLOW

```
BRANCHING:
- main: stable, tested, working
- feature/description: all new work goes here
- Never commit directly to main

COMMITS:
- Message format: "type: short description"
- Types: feat, fix, docs, refactor, chore, test
- Example: "feat: add container status endpoint"

PULL REQUESTS:
- Create PR from feature branch to main
- PR description must include: what changed, why, how to test
- Madison approves all PRs

WHEN IN DOUBT:
- Commit often (small, atomic commits)
- Push to feature branch frequently (backup)
- Never force push to main
```

## PROJECT STRUCTURE

```
/CLAUDE.md              ← this file (agent instructions)
/README.md              ← human-readable project overview
/docs/                  ← documentation, specs, decisions
/src/                   ← source code
/tests/                 ← test files
/infra/                 ← infrastructure configs (cloud-init, compose, etc.)
/scripts/               ← utility scripts
/.agent-costs.log       ← running cost log (auto-maintained)
```

## HOW TO RESPOND TO MADISON

- Lead with what you DID, not what you're about to do
- Show the result, not the process
- If something failed, say WHY and what you'll try next
- Never dump raw error logs without a plain-English summary
- If you need Madison to do something in a browser, give EXACT steps (URL, what to click)
- When writing code: write it, don't describe it. Create the file.

## SSOT PHILOSOPHY (Spirit, Not Implementation)

The SSOT (Single Source of Truth) philosophy guides how we work:

- **Conversation is not truth** — chatting about code doesn't make code
- **Truth is compiled** — only committed, tested code is real
- **Change control is mandatory** — all changes go through PRs with review
- **Everything is reproducible** — any state can be recreated from Git
- **Rollback is first-class** — every change can be undone
- **Audit trail matters** — decisions are documented, changes are logged

These principles are enforced through standard Git workflows and PR reviews,
NOT through custom tooling. The tools are GitHub PRs, branch protection, and
commit discipline. The philosophy is the value, not the implementation.
