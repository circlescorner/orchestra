# FUTILITY'S — DOCUMENT INVENTORY

**Date**: 2026-02-15
**Purpose**: Complete list of every document that should exist in the repository, what each contains, and its current status.

---

## DOCUMENTS IN THIS HANDOFF PACKAGE

These are the new canonical documents being delivered now. They supersede and consolidate everything that came before.

| File | Purpose | Status |
|------|---------|--------|
| `00-MASTER-SPEC.md` | Complete system specification — philosophy, architecture, pipeline, deployment status, cost model, decisions | **NEW — This is the single source of truth for the system design** |
| `01-HANDOFF.md` | Full context handoff for anyone (human or AI) picking up this project cold | **NEW — Read this first** |
| `02-PLAN-OF-ACTION.md` | Step-by-step plan from current state through all phases | **NEW — This is the roadmap** |
| `03-DOCUMENT-INVENTORY.md` | This file. What documents exist and what to do with them | **NEW** |

---

## DOCUMENTS YOU SHOULD HAVE IN YOUR REPO

### Core Documents (Keep and Maintain)

| File | Location | Purpose | Action Needed |
|------|----------|---------|---------------|
| `README.md` | `/README.md` | Project overview, quick start, tech stack | **UPDATE** — should reflect current state, link to docs |
| `AI-COLLABORATION-GUIDE.md` | `/docs/AI-COLLABORATION-GUIDE.md` | How Claude should interact with this project (formatting, patterns, rules) | **KEEP AS-IS** — this is well-written and critical for session continuity |
| `DECISIONS-LOG.md` | `/docs/DECISIONS-LOG.md` | Architecture Decision Records (DEC-001 through DEC-028+) | **KEEP AND CONTINUE** — add new decisions as they're made |

### Infrastructure Documents (Keep and Update)

| File | Location | Purpose | Action Needed |
|------|----------|---------|---------------|
| `ARCHITECTURE.md` | `/docs/ARCHITECTURE.md` | Technical architecture details | **UPDATE** — align with 00-MASTER-SPEC.md, add Cloudflare details |
| `SECURITY-MODEL.md` | `/docs/SECURITY-MODEL.md` | Authentication, secrets management, access control | **UPDATE** — add Cloudflare Origin Cert model, current auth flow |
| `SYSTEM-OVERVIEW.md` | `/docs/SYSTEM-OVERVIEW.md` | High-level what and why | **UPDATE or REPLACE** — 00-MASTER-SPEC.md covers this more completely |

### Operational Documents (Keep and Update)

| File | Location | Purpose | Action Needed |
|------|----------|---------|---------------|
| `OPERATIONS-RUNBOOK.md` | `/docs/OPERATIONS-RUNBOOK.md` | Day-to-day operations, troubleshooting | **UPDATE** — add Cloudflare-specific procedures |
| `EVOLUTION-PLAN.md` | `/docs/EVOLUTION-PLAN.md` | Phase roadmap | **REPLACE** — 02-PLAN-OF-ACTION.md is now the canonical roadmap |
| `OPEN-QUESTIONS.md` | `/docs/OPEN-QUESTIONS.md` | Tracked questions and resolutions | **UPDATE** — all Q1-Q17 should be marked resolved per our sessions |

### Infrastructure Files (Keep)

| File | Location | Purpose | Action Needed |
|------|----------|---------|---------------|
| `cloud-init-phase1.yml` | `/infra/cloud-init-phase1.yml` | Bootstrap script for hub droplet | **REPLACE** — needs clean rewrite incorporating all fixes + Cloudflare |
| `docker-compose.yml` | Embedded in cloud-init | Container orchestration | Part of cloud-init |
| `Caddyfile` | Embedded in cloud-init | Reverse proxy config | Part of cloud-init |
| `Authelia config` | Embedded in cloud-init | Authentication config | Part of cloud-init |

### Application Files (Keep)

| File | Location | Purpose | Action Needed |
|------|----------|---------|---------------|
| `app.py` | `/dashboard/app.py` | Flask dashboard application | **KEEP** — may need updates for Cloudflare HTTPS URLs |
| `Dockerfile` | `/dashboard/Dockerfile` | Dashboard container build | **KEEP** |
| `requirements.txt` | `/dashboard/requirements.txt` | Python dependencies | **KEEP** |

---

## DOCUMENTS THAT MAY EXIST AND SHOULD BE CLEANED UP

These files were created during the iterative development process and are now redundant:

| File | Reason to Remove | Replaced By |
|------|-----------------|-------------|
| `PHASE-1-DEPLOYMENT.md` | Superseded | 02-PLAN-OF-ACTION.md |
| `DEPLOYMENT-INSTRUCTIONS.md` | Superseded | 02-PLAN-OF-ACTION.md |
| `PHASE-1-READINESS-SUMMARY.md` | One-time assessment, now outdated | 00-MASTER-SPEC.md Part 7 |
| `QUICK-REFERENCE.md` | Superseded | 02-PLAN-OF-ACTION.md |
| `HOW-TO-SYNC-TO-GIT.md` | One-time use guide | Not needed in repo |
| `CHANGE-MANAGEMENT.md` | Covered by AI-COLLABORATION-GUIDE.md + DECISIONS-LOG.md | Those two documents |
| `cloud-init-phase1-CLEAN.yml` | Failed attempt | New clean cloud-init needed |
| `cloud-init-phase1-FIXED.yml` | Failed attempt | New clean cloud-init needed |
| `cloud-init-phase1-CORRECTED.yml` | Failed attempt | New clean cloud-init needed |
| `cloud-init-phase1-PRODUCTION.yml` | Partial attempt | New clean cloud-init needed |

**Recommendation**: Don't delete the old cloud-init attempts immediately. Move them to an `/infra/archive/` directory so you have a record of what was tried. Delete them after Phase 1 is confirmed working.

---

## DOCUMENTS THAT DO NOT EXIST YET BUT SHOULD

These should be created as the project progresses:

| File | When to Create | Purpose |
|------|---------------|---------|
| `CHANGELOG.md` | After Phase 1 works | Track what changed between versions |
| `SECRETS-INVENTORY.md` | After Phase 1 works | Document what secrets exist, where they're stored, rotation schedule (DO NOT put actual secrets in this file) |
| `INCIDENT-LOG.md` | When something breaks in production | Record what happened, root cause, fix applied |
| `COST-TRACKING.md` | When workers start spawning | Monthly cost breakdown, budget alerts |
| `BOT-CONTRACTS.md` | Phase 5 | Define what each bot service accepts/returns |
| `API-REFERENCE.md` | Phase 4+ | Document internal APIs |

---

## THE COMPILER SPEC (Separate from fixitfixit)

The MASTER compiler spec is a separate body of work. It has been developed through a series of patches:

| Version | What It Added |
|---------|--------------|
| v3.0 | Base spec: deployment topology, pipeline stages, lane system, budget model |
| v3.1 | LLM selection criteria, parallel evaluation, cost escalation gates |
| v3.2 | Protected zones, PATCHGIT paste mode, size bounds |
| v3.3 | Structured confirm screen, post-confirm lifecycle, audit storage |
| v3.4 | Canonical PatchOps JSON + DiffPreview, deterministic executor, gh CLI for PRs, SQLite job model |
| v3.5 | Repo configuration, session model, Lane 0 intelligence, Panel Review optimization, failure recovery |

These patches exist as diff files (0001-master-v3.1.patch through 0005-master-v3.5.patch). The compiled result is the MASTER v3.5 document.

**Recommendation**: Include the compiled MASTER v3.5 in the repo as `/docs/COMPILER-MASTER-v3.5.md` and keep the patches in `/docs/compiler-patches/` for history.

---

## RECOMMENDED FINAL REPO STRUCTURE

```
fixitfixit/
├── README.md                              # Updated project overview
├── docs/
│   ├── 00-MASTER-SPEC.md                  # ← FROM THIS HANDOFF
│   ├── 01-HANDOFF.md                      # ← FROM THIS HANDOFF
│   ├── 02-PLAN-OF-ACTION.md               # ← FROM THIS HANDOFF
│   ├── 03-DOCUMENT-INVENTORY.md           # ← FROM THIS HANDOFF (this file)
│   ├── AI-COLLABORATION-GUIDE.md          # Existing (keep as-is)
│   ├── DECISIONS-LOG.md                   # Existing (keep updating)
│   ├── OPEN-QUESTIONS.md                  # Existing (update status)
│   ├── ARCHITECTURE.md                    # Existing (update to match spec)
│   ├── SECURITY-MODEL.md                  # Existing (update for Cloudflare)
│   ├── OPERATIONS-RUNBOOK.md              # Existing (update)
│   └── COMPILER-MASTER-v3.5.md            # Compiled compiler spec
├── infra/
│   ├── cloud-init-phase1.yml              # Clean, working bootstrap
│   └── archive/                           # Old attempts (for reference)
│       ├── cloud-init-phase1-CLEAN.yml
│       ├── cloud-init-phase1-FIXED.yml
│       └── cloud-init-phase1-CORRECTED.yml
├── dashboard/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── compiler-patches/                       # MASTER spec evolution history
│   ├── 0001-master-v3.1.patch
│   ├── 0002-master-v3.2.patch
│   ├── 0003-master-v3.3.patch
│   ├── 0004-master-v3.4.patch
│   └── 0005-master-v3.5.patch
├── scripts/                               # Helper scripts (as needed)
├── .gitignore
└── LICENSE
```

---

## GIT WORKFLOW FOR ADDING THESE DOCUMENTS

```bash
# 1. Navigate to your repo
cd /path/to/fixitfixit

# 2. Create a branch for the handoff
git checkout -b handoff-consolidation

# 3. Copy the four new handoff documents into docs/
cp ~/Downloads/00-MASTER-SPEC.md docs/
cp ~/Downloads/01-HANDOFF.md docs/
cp ~/Downloads/02-PLAN-OF-ACTION.md docs/
cp ~/Downloads/03-DOCUMENT-INVENTORY.md docs/

# 4. Move old cloud-init attempts to archive
mkdir -p infra/archive
git mv infra/cloud-init-phase1-CLEAN.yml infra/archive/ 2>/dev/null
git mv infra/cloud-init-phase1-FIXED.yml infra/archive/ 2>/dev/null
git mv infra/cloud-init-phase1-CORRECTED.yml infra/archive/ 2>/dev/null

# 5. Stage everything
git add docs/00-MASTER-SPEC.md
git add docs/01-HANDOFF.md
git add docs/02-PLAN-OF-ACTION.md
git add docs/03-DOCUMENT-INVENTORY.md
git add infra/archive/

# 6. Commit
git commit -m "Add consolidated handoff package

- 00-MASTER-SPEC.md: Complete system specification
- 01-HANDOFF.md: Full context handoff for new sessions
- 02-PLAN-OF-ACTION.md: Step-by-step roadmap
- 03-DOCUMENT-INVENTORY.md: Document inventory and cleanup guide
- Archived old cloud-init attempts"

# 7. Push
git push origin handoff-consolidation

# 8. Create PR (or merge directly if you prefer)
# Then tag after merge:
git tag handoff-v1.0
git push origin handoff-v1.0
```

---

## HOW TO USE THESE DOCUMENTS GOING FORWARD

**Starting a new Claude conversation**:
1. Upload your repo zip (or at minimum, these four handoff docs + AI-COLLABORATION-GUIDE.md)
2. Say: "Read the handoff documents in /docs. Here's where we are: [current status]"
3. Claude should read 01-HANDOFF.md first, then 00-MASTER-SPEC.md, then 02-PLAN-OF-ACTION.md

**Making a decision**:
1. Add it to DECISIONS-LOG.md with the next DEC number
2. Commit with a clear message

**Resolving a question**:
1. Update OPEN-QUESTIONS.md
2. Reference the decision in DECISIONS-LOG.md if applicable

**Completing a phase**:
1. Tag the repo (e.g., `phase1-v1.0`)
2. Update 02-PLAN-OF-ACTION.md (check off completed items)
3. Update 00-MASTER-SPEC.md Part 7 (deployment status)
4. Take a droplet snapshot
