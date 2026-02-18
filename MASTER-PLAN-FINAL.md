# CONSOLIDATED MASTER PLAN
## The Orchestrated Future — All Projects Unified

**Version**: 2.0  
**Date**: 2026-02-17  
**Synthesized from**: 42 documents across 5 source repos + 95-question alignment Q&A  
**Owner**: The operator  
**Cost**: $55-65/month (gateway) + $24-48/month (Dev Plane when running)

---

## Current Status (2026-02-17)

| Phase | Name | Status |
|-------|------|--------|
| Phase 0 | Organize | ✅ COMPLETE |
| Phase 1 | Infrastructure | ✅ COMPLETE — glondor.xyz live |
| Phase 1b | Dev Plane | ⏳ IN PROGRESS — at DEPLOY.md Step 4a |
| Phase 1c | Dev Environment | ⏳ PENDING |
| Phase 2 | SSOT Engine | 🔒 BLOCKED — waiting on Dev Plane completion |

> **Gate Rule**: Dev Plane must be 100% complete before SSOT work begins.

---

## EXECUTIVE SUMMARY

This plan consolidates **4 real projects** into **2 products** with **1 orchestration system** controlling everything. We eliminate duplicate concepts, scrap what doesn't work, and create an executable phased roadmap.

### The Two Products

**Product 1: Dev Plane** (formerly "fixitfixit" / "Dev Sandbox Hub")
- **Purpose**: Cloud development factory — gateway + on-demand desktop rooms on glondor.xyz
- **Value**: Web-accessible dev environment, room spawning, container management, embedded desktops
- **Status**: Phase 1b in progress (DEPLOY.md Step 4a)
- **SSOT relationship**: Dev Plane is the FACTORY that builds products. SSOT is a PRODUCT built by the factory.

**Product 2: Futility's SSOT Engine** (formerly "MVP-FutilitySSOT")
- **Purpose**: Conversation-to-code compiler with human approval gates
- **Value**: Turn chat into versioned, audited, reversible Git commits
- **Status**: Spec complete, blocked on Dev Plane completion
- **Target users**: Factory mechanics ("5 seconds of patience")

### The One Orchestra (THIS PROJECT)

The meta-layer that orchestrates:
- **Kilo Code** (this AI) for development
- **OpenRouter** (200+ models) for cost-efficient AI routing
- **DigitalOcean** for cloud infrastructure
- **Cloudflare** for security/SSL
- **GitHub** for version control
- **Web Dashboard** for unified control

---

## CRITICAL DECISIONS (What We're Throwing Away)

### ❌ Scrapped

1. **Custom Git sync/backup system** — GitHub already does this
2. **Custom deployment system** — Docker Compose + cloud-init work fine
3. **Custom auth wizard** — Use Cloudflare Access (free, zero-trust, 10 min setup)
4. **Custom dashboard first** — Use Portainer (free, proven) until infrastructure is stable
5. **Authelia complexity** — Defer until later, use Cloudflare Access first
6. **20+ repos with names like "asdf", "sandbox2"** — Archive them all
7. **Building before infrastructure exists** — Dev Plane MUST work before SSOT
8. **Removed projects** — Not part of the plan

### ✅ Kept

1. **OpenRouter as AI router** — One API key, 200+ models, built-in cost caps
2. **NVIDIA NIM free tier** — 40 req/min for simple tasks (formatting, docs)
3. **Cloudflare Origin Certs** — Free SSL, simpler than Let's Encrypt
4. **Cloud-init automation** — Proven, repeatable, version-controlled deployments
5. **Reserved IP on DigitalOcean** — Persist through rebuilds
6. **SSOT philosophy** — "Truth is compiled, not spoken" is the core value
7. **Confirm screen is sacred** — Human approval gate for all AI-generated changes
8. **Cost-based model routing** — Simple→Haiku, Standard→GPT-4o-mini, Complex→Sonnet

---

## ARCHITECTURE OVERVIEW

### Two-Machine Split: Gateway + On-Demand Dev Plane

```
┌─────────────────────────────────────────────────────────────┐
│                   CLOUDFLARE (Free Tier)                     │
│  - SSL/TLS (Full Strict with Origin Certs)                  │
│  - Access (Zero Trust Email Auth)                           │
│  - DDoS Protection                                          │
│  - Wildcard DNS *.glondor.xyz                               │
└──────────────────────────┬──────────────────────────────────┘
                           │
              ┌────────────┴────────────┐
              ▼                         ▼
┌──────────────────────────┐  ┌──────────────────────────────┐
│  GATEWAY (Always-On)     │  │  DEV PLANE (On-Demand)       │
│  glondor.xyz             │  │  Stronger machine             │
│  ~$6/mo, 1cpu/1gb        │  │  $24-48/mo when running       │
│                          │  │                               │
│  ┌────────────────────┐  │  │  ┌─────────────────────────┐ │
│  │ Caddy (proxy)      │  │  │  │ Apache Guacamole        │ │
│  │ Cloudflare Access  │  │  │  │ (desktop gateway)       │ │
│  │ Gateway Dashboard  │──┼──┤  │                         │ │
│  │ Portainer          │  │  │  ├─────────────────────────┤ │
│  │ ttyd (terminal)    │  │  │  │ Dev Plane Dashboard     │ │
│  └────────────────────┘  │  │  │ Room lifecycle mgmt     │ │
│                          │  │  │ Portainer               │ │
│  app/ evolves into       │  │  │ ttyd                    │ │
│  Gateway Dashboard       │  │  └─────────────────────────┘ │
└──────────────────────────┘  │                               │
                              │  devplane/ stays as           │
                              │  Dev Plane Dashboard          │
                              │                               │
                              │  ┌─────────┐ ┌─────────┐     │
                              │  │ Room 1  │ │ Room 2  │     │
                              │  │ XFCE+   │ │ XFCE+   │     │
                              │  │ XRDP    │ │ XRDP    │     │
                              │  └─────────┘ └─────────┘     │
                              └──────────────────────────────┘
                                        │
                                        ▼
                              ┌──────────────────────────────┐
                              │  ORCHESTRA CONTROL PANEL      │
                              │  (Local or Gateway-hosted)    │
                              │  - Manages all projects       │
                              │  - Routes AI via OpenRouter   │
                              │  - Controls DO via API        │
                              └──────┬──────────┬─────────────┘
                                     │          │
                                 ┌───▼────┐ ┌───▼──────┐
                                 │ Kilo   │ │OpenRouter│
                                 │ Code   │ │(200+     │
                                 │ MCP    │ │ models)  │
                                 └────────┘ └──────────┘
```

### Single-Page UX

Both machines are managed from one interface. The Gateway Dashboard provides the entry point; when the Dev Plane is spun up, its dashboard becomes accessible through the gateway proxy.

### Request Routing

```
User Browser
  │
  ├─ glondor.xyz/               → Gateway Dashboard (always-on)
  ├─ glondor.xyz/devplane       → Dev Plane Dashboard (rooms + droplets)
  ├─ glondor.xyz/guacamole/     → Guacamole client endpoint
  ├─ glondor.xyz/portainer/     → Portainer UI
  └─ glondor.xyz/terminal/      → ttyd web terminal
```

All routes go through Cloudflare Access → Caddy → appropriate service.

### DNS / Routing Strategy

| Type | Name | Value | Proxy |
|------|------|-------|-------|
| A | `@` | Gateway IP | ON |
| A | `*` | Gateway IP | ON |

Room subdomains (`room1.glondor.xyz`, etc.) resolve to the **gateway/control plane**, not directly to room droplets. Caddy routes to Guacamole, which connects to rooms over VPC. This means:
- Single point of auth via Cloudflare Access
- Room droplets need no public HTTPS/certs
- Rooms can live in VPC with no public IP

---

## THE PHASES (Executable Roadmap)

### PHASE 0: ORGANIZE ✅ COMPLETE

**Goal**: Clean slate, agent system ready, every project has a home.

**Completed**:
- ✅ Created OpenRouter account
- ✅ Created DigitalOcean account
- ✅ Configured Kilo Code MCP servers for OpenRouter + DigitalOcean
- ✅ Cloned all source repos into `sources/` directory
- ✅ Cataloged 42 source documents
- ✅ Created Orchestra Control Panel
- ✅ Verified all API connections
- ✅ Identified overlap/duplicates across repos
- ✅ Created consolidated master plan

---

### PHASE 1: INFRASTRUCTURE ✅ COMPLETE

**Goal**: glondor.xyz loads in browser. Login works. Portainer visible.

**Completed**:
- ✅ Cloudflare configured with Origin Certs + Access
- ✅ DigitalOcean droplet deployed with cloud-init
- ✅ Caddy reverse proxy routing to services
- ✅ Portainer, ttyd running
- ✅ glondor.xyz accessible and authenticated

**Cost**: ~$6/mo (gateway droplet s-1vcpu-1gb + backups)

---

### PHASE 1b: DEV PLANE ⏳ IN PROGRESS

**Goal**: Upgrade glondor.xyz from simple gateway into a **Dev Plane** that orchestrates multiple cloud instances with embedded desktop "rooms".

**Current position**: [`devplane/DEPLOY.md`](devplane/DEPLOY.md) Step 4a

#### Architecture Summary

- **Apache Guacamole** chosen over Kasm Workspaces:
  - Free and unlimited (no session caps)
  - Lightweight (~256MB RAM on control plane)
  - Cloud-agnostic (works with DO now, Hetzner later)
  - Real VMs with full persistence (not ephemeral containers)
  - Native HTML5 iframe embedding
- **All traffic through control plane** — single auth point, rooms have no public IP
- **Room lifecycle**: Spawn via DO API → cloud-init provisions Ubuntu+XFCE+XRDP → auto-register in Guacamole → embed in dashboard iframe
- **Security**: Cloudflare Access → Caddy → Guacamole auth tied to session → rooms in VPC only

#### Build Plan

| Sub-Phase | Goal | Key Deliverable |
|-----------|------|-----------------|
| 1b.1 Dashboard + Droplet Mgmt | Extend FastAPI with droplet CRUD via DO API. **Note**: extends existing `devplane/app/main.py` and `devplane/app/templates/dashboard.html` — not a new app. | Spawn/destroy droplets from UI |
| 1b.2 Guacamole | Add guacd + guacamole containers (two containers: `guacd` daemon + `guacamole` web app communicating over internal Docker network), Caddy route proxying the web app, header auth | Manual RDP/VNC connection works |
| 1b.3 Room Spawning | Room cloud-init template (uses cloud-init with XFCE desktop + VNC server, adapted from `cloud-init-hetzner.yml`), room management API, auto-register in Guacamole | Click "Spawn Room" → desktop appears |
| 1b.4 Room Viewing | Grid/Tabs/Focus layouts, iframe embedding, clipboard sharing | See 2+ desktops side-by-side in browser |
| 1b.5 Budget Controller | Add budget enforcement module that reads caps from [`BUDGET.md`](BUDGET.md), blocks API calls that would exceed caps, tracks spend in database, displays real-time spend vs caps in dashboard | Budget enforcement + cost tracking |
| 1b.6 Dry-Run Validation | Add dry-run validation step to chapter workflow. Each chapter gets a Dry-Run section that verifies prerequisites before marking as READY. | Chapters validated before execution |

#### UI Spec Summary

- **Tech stack**: FastAPI + Jinja2 + HTMX + Alpine.js + Tailwind CSS (CDN)
- **Key pages**: Dashboard (`/`), Room Manager (`/rooms`), Room Viewer (`/rooms/view`), Droplet Manager (`/droplets`), Settings (`/settings`)
- **Layout modes**: Grid (2-4 rooms), Tabs (4+ rooms), Focus (single room fullscreen)
- **HTMX pattern**: Server-rendered partials, 5s polling for status, no heavy JS framework
- **Responsive**: Desktop grid → Tablet tabs → Mobile focus-only

#### Tracked Tasks

- [ ] Complete DEPLOY.md Step 4a onward
- [ ] MCP server repair (configure OpenRouter routing profiles + MCP for Kilo Code; enable human-gated escalation to Claude Opus 4.6 if available)
- [ ] Sub-phases 1b.1 through 1b.6 as listed above

**Cost**: Control plane ~$18-27/mo + per-room costs ($24-48/mo per room when running)

**Success criteria**: Spawn a desktop room from glondor.xyz, see it appear in the UI, click to view the desktop embedded in the browser.

---

### PHASE 1c: DEV ENVIRONMENT ⏳ PENDING

**Goal**: Develop from browser. Web terminal accessible. Full dev toolchain.

**Steps**:
- [ ] Access ttyd via glondor.xyz/terminal
- [ ] Install dev tools (Node, Python, Git, tmux)
- [ ] Clone repos onto droplet
- [ ] Set up tmux for persistent sessions
- [ ] MCP server repair — configure custom routing profiles, verify OpenRouter + DigitalOcean MCP integrations, and document how to switch routing to locally hosted models on Dev Plane rooms
- [ ] Verify: edit code, run tests, commit from browser

**Cost**: $0 (uses existing infrastructure)

> **Gate**: Phase 1b + 1c must be 100% complete before Phase 2 begins.

---

### PHASE 2: FUTILITY'S SSOT ENGINE

**Goal**: First deployable SSOT system. The full product — not a simplified MVP.

**SSOT ≠ Dev Plane** — SSOT is a PRODUCT built by the Dev Plane factory. The Dev Plane is the workshop; SSOT is what gets built in it.

**Target users**: Factory mechanics with "5 seconds of patience" — the UI must be fast, obvious, and forgiving.

#### First Deployable Version

The core pipeline that proves the concept end-to-end:

```
User Chat → AI Interpret → Show Patch → Confirm? → Git PR → Truth
```

**Includes in first version**:
- Web UI: type a change request in English
- AI interprets into a code patch (via OpenRouter)
- Sacred confirm screen shows the diff
- Approve → committed to Git with full audit trail
- Reject → logged and discarded
- GitHub PR workflow for human review

#### Full SSOT Spec (phased rollout)

| Sub-Phase | Scope |
|-----------|-------|
| 2a: Core Pipeline | Chat → patch → confirm → Git PR → truth pipeline. **5-step pipeline**: (1) Chat input, (2) AI generates patch, (3) Confirm screen review, (4) Git PR creation, (5) Merge to truth. App lives in `ssot/` directory, uses FastAPI + HTMX + Tailwind CSS, Git backend via GitPython. |
| 2b: Confidence & Review | Confidence scoring: **C0** = lowest (AI guessing, requires full human review), **C1** = low (AI somewhat confident, human review recommended), **C2** = medium (AI confident, panel review for changes), **C3** = highest (auto-approve with audit trail). Risk flags for C2+ changes. |
| 2c: Protection & Audit | Protected zones enforcement (require manager PIN — numeric code), budget tracking, manager PIN workflow. Audit trail logs every change attempt with timestamp/user/confidence level/approval status. |
| 2d: Advanced Input | Voice input, photo input (LATER — not in first deployable) |
| 2e: Bot Services | **Explicitly experimental/flexible.** Start with ONE bot (health check) and build the plugin framework around it. Bot plugin interface: abstract Python class with `run()`, `configure()`, `status()` methods. Future bots: frontdesk, ingestor, evaluators, orchestrator. |

**Tech Stack**:
- FastAPI app on droplet (runs in container)
- OpenRouter API for interpretation
- Git CLI for commits
- PostgreSQL for audit log + state
- GitHub PRs for human review

**What is explicitly LATER**:
- ❌ Voice/photo input (Phase 2d, not first deployable)
- ❌ Bot swarm (Phase 2e, experimental)
- ❌ Knowledge graph (Phase 3+)
- ❌ Obsidian integration (Phase 3+)

---

### PHASE 3: HARDENING & EXPANSION

**Goal**: Security hardening, auth upgrade, advanced features.

| Sub-Phase | Scope |
|-----------|-------|
| 3a: Auth Upgrade | Authelia + 2FA + Face ID (Cloudflare Access remains fallback) |
| 3b: Cloudflare Hardening | WAF rules, rate limiting, IP allowlisting, DDoS tuning |
| 3c: Database & Persistence | PostgreSQL + pgvector for audit logs, proposals, votes, knowledge |
| 3d: SSOT Expansion | Knowledge graph (uses D3.js or vis.js for visualization), Obsidian export (generates markdown with [[wiki-links]]), cross-source verification, contradiction detection |
| 3e: Multi-Cloud (Hetzner) | Abstract `CloudProvider` Python class with concrete implementations for DO and Hetzner. WireGuard tunnels connect Hetzner rooms to DO control plane. Spawn rooms on DO or Hetzner from same UI. |

---

### PHASE 4: SELF-BUILDING SYSTEM (Long-Term Vision)

**Goal**: The system starts building itself.

> **Note**: This is a RESEARCH/DESIGN phase, not full implementation. Focus on architecture document + proof-of-concept (stale entry detection).

- SSOT repository (approved truth content)
- Proposed truth repository (overlay/patches)
- Book repository (wiki derived from SSOT)
- **The system starts building itself** — institutional memory compiler that outlives individuals

---``

## COST MODEL

### Gateway (Always-On) — ~$6/mo

| Service | Purpose | Cost |
|---------|---------|------|
| Gateway Droplet | s-1vcpu-1gb | $6.00 |
| Backups | Weekly snapshots | ~$1.20 |
| Reserved IP | Persist through rebuilds | $0 (free with droplet) |
| Cloudflare | SSL + Access + DNS | $0 |
| **Subtotal** | | **~$7.20/mo** |

### Dev Plane (On-Demand) — $24-48/mo when running

| Service | Purpose | Cost |
|---------|---------|------|
| Dev Plane Droplet | s-2vcpu-2gb (control plane) | $18.00/mo |
| Backups | | $3.60/mo |
| Reserved IP | | $5.00/mo |
| **Subtotal** | | **~$26.60/mo** |

### Per Room (On-Demand)

| Size | Monthly (always-on) | Hourly |
|------|-------------------|--------|
| s-2vcpu-4gb | $24.00 | $0.036 |
| s-4vcpu-8gb | $48.00 | $0.071 |

### Example Scenarios

| Scenario | Monthly Cost |
|----------|-------------|
| Gateway only (idle) | ~$7 |
| Gateway + Dev Plane, no rooms | ~$34 |
| Gateway + Dev Plane + 1 room (4hrs/day) | ~$38 |
| Gateway + Dev Plane + 2 rooms (4hrs/day each) | ~$42 |

### AI / Service Costs

| Service | Purpose | Cost |
|---------|---------|------|
| Claude Pro | Planning (existing) | $20 |
| OpenRouter | AI routing (capped) | $20-30 |
| NVIDIA NIM | Bulk tasks | $0 (free tier) |
| **Subtotal** | | **$40-50/mo** |

### Budget Caps

**Budget Authority**: See [`BUDGET.md`](BUDGET.md) for current budget caps and spending limits. Any single action >$0.50 requires human approval.

### Multi-Cloud Savings (Future — Hetzner)

Hetzner rooms ~40% cheaper for equivalent specs:
- CX21 (2vCPU/4GB): €4.85/mo vs DO $24/mo

---

## MODEL ROUTING STRATEGY

```javascript
// Automatic cost-based routing
simple    → anthropic/claude-3.5-haiku     ($0.001/req) or NVIDIA NIM (free)
standard  → openai/gpt-4o-mini             ($0.003/req)
complex   → anthropic/claude-3.5-sonnet    ($0.02/req)
premium   → claude-opus-4.6 (human-gated; OpenRouter or direct, if available)
emergency → claude-direct-api              (use sparingly)
```

**Examples**:
- **Simple** (formatting, renaming, boilerplate, docs) → Haiku or NIM
- **Standard** (code gen, debugging, refactoring) → GPT-4o-mini
- **Complex** (architecture, multi-file, planning) → Sonnet

---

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
- PR description: what changed, why, how to test
- The owner approves all PRs
```

**Kilo Code handles all Git commands** — you just say "commit this" and approve.

---

## PRIME DIRECTIVES (Non-Negotiable)

| ID | Directive | Meaning |
|----|-----------|---------|
| D0.1 | **SSOT is sacred** | Never edit authoritative truth without human approval |
| D0.2 | **Conversation is not truth** | Chat is untrusted unless SSOT-backed |
| D0.3 | **Truth is compiled** | Only deterministic code produces truth |
| D0.4 | **Change control is mandatory** | All changes go through PRs |
| D0.5 | **Everything is reproducible** | Log inputs, model versions, configs, outputs |
| D0.6 | **Rollback is first-class** | Every change can be undone |
| D0.7 | **Confirm screen is sacred** | Human approval gate is never bypassed |

---

## DECISION FRAMEWORK

Before starting any new work:

1. **Does it violate a Prime Directive?** → Don't do it.
2. **Does it require a PR?** → Yes, always.
3. **Is the confirm screen involved?** → If it changes production, yes.
4. **Is it within the current phase?** → Don't jump phases.
5. **Is it documented?** → If not, document first.
6. **Can it be rolled back?** → If not, redesign until it can.

---

## EMERGENCY PROCEDURES

### If glondor.xyz goes down:
1. Check DigitalOcean → is droplet running?
2. If not, create new droplet from snapshot
3. Reassign Reserved IP
4. Wait for boot, verify containers

### If you lose Cloudflare access:
1. Change nameservers back to DigitalOcean at Namecheap
2. Re-add DNS records in DigitalOcean
3. Reconfigure Caddy for Let's Encrypt

### If you lose DigitalOcean access:
1. Use recovery codes (save these!)
2. Contact DO support with verification
3. Worst case: start fresh, DNS still works via Cloudflare

### If repo gets corrupted:
1. Checkout known-good tag from Git history
2. Cloud-init can rebuild from scratch
3. Recoverability is the whole point

---

## SUCCESS METRICS

### Phase 1 ✅
- ✅ glondor.xyz loads on iPhone
- ✅ Cloudflare Access login works
- ✅ Portainer visible and functional
- ✅ Containers running
- ✅ Deployment reproducible from cloud-init

### Phase 1b (Dev Plane)
- [ ] Spawn a desktop room from glondor.xyz UI
- [ ] See room appear with status updates
- [ ] Click to view desktop embedded in browser
- [ ] Manage rooms (create/destroy) from single interface

### Phase 2 (SSOT)
- [ ] Type chat message → see patch proposal
- [ ] Approve patch → Git PR created
- [ ] Reject patch → logged to audit
- [ ] End-to-end: chat → PR → merge → truth
- [ ] Confidence scoring operational (C0-C3)

### Long-Term
- ✅ No more redesigning
- ✅ No more starting over
- ✅ Incremental shipping
- ✅ Cost under $100/month
- ✅ System builds itself

---

## THE PHILOSOPHY (Why This Matters)

> **The Problem**: Chat is treated as truth, decisions happen informally, knowledge drifts, history is fragmented, authority is unclear.

> **The Solution**: Conversation is provisional. Only compiled, gated, versioned artifacts are authoritative. An LLM can interpret and propose, but only deterministic code compiles truth. Only humans authorize it.

> **The Vision**: A system that ingests messy human reality, structures it, verifies it, justifies it, versions it, preserves it, makes it queryable, and makes it survivable. It outlives individuals, prevents drift, and makes organizations remember.

**Truth is not spoken. Truth is compiled.**

---

## DEPRECATED / SUPERSEDED

The following have been archived or superseded by this plan:

| Item | Status | Replaced By |
|------|--------|-------------|
| Old domain references | SUPERSEDED | `glondor.xyz` |
| "Dev Sandbox Hub" naming | SUPERSEDED | "Dev Plane" |
| Removed external projects | REMOVED | Not part of plan |
| 570-line cloud-init | SUPERSEDED | Simplified cloud-init + [`devplane/docker-compose.yml`](devplane/docker-compose.yml) |
| 13-phase SSOT roadmap | COMPRESSED | 5 sub-phases within Phase 2 |
| Kasm Workspaces consideration | DECIDED | Apache Guacamole chosen |
| Authelia-first auth strategy | DEFERRED | Cloudflare Access first, Authelia in Phase 3a |
| Custom Flask dashboard first | DEFERRED | Portainer first, then FastAPI+HTMX dashboard |
| `sources/sandbox/` orchestrator | ARCHIVED | Superseded by `devplane/` |
| `sources/fixitfixit/` | ARCHIVED | Concepts absorbed into Dev Plane |

Archived source materials remain in `sources/` for reference. Plan documents archived in `plans/`.

---

## FILES & PROJECT STRUCTURE

### Orchestration System (This Project — `orchestra/`)
- [`MASTER-PLAN-FINAL.md`](MASTER-PLAN-FINAL.md) — This file (single source of truth for the project)
- [`BUILDERS-MANIFESTO.md`](BUILDERS-MANIFESTO.md) — Operating contract for builders
- [`CHANGE-LOG.md`](CHANGE-LOG.md) — Change and decision history
- `ALIGNMENT-PLAN.md` (see orchestra-archive for historical reference) — 95-question alignment Q&A
- `ORCHESTRATION-FRAMEWORK.md` (see orchestra-archive for historical reference) — Kilo Code orchestration patterns
- [`app/server.py`](app/server.py) — Gateway Dashboard (FastAPI)
- [`app/templates/`](app/templates/base.html) — Gateway Web UI

### Dev Plane (`devplane/`)
- [`devplane/README.md`](devplane/README.md) — Dev Plane application docs
- [`devplane/DEPLOY.md`](devplane/DEPLOY.md) — Dev Plane deployment guide
- [`devplane/docker-compose.yml`](devplane/docker-compose.yml) — Container orchestration
- [`devplane/app/main.py`](devplane/app/main.py) — Dev Plane Dashboard (FastAPI)

---

## CONCLUSION

This plan consolidates:
- ✅ 42 documents analyzed
- ✅ 95 alignment questions answered
- ✅ 8 overlapping concepts resolved
- ✅ 4 projects unified into 2 products
- ✅ 1 orchestration system coordinating everything
- ✅ Gateway + on-demand architecture for cost efficiency
- ✅ Clear phase gates (Dev Plane before SSOT)
- ✅ Cost optimized with on-demand scaling

**No more redesigning. No more starting over. We execute.**

Phase 0 ✅ → Phase 1 ✅ → Phase 1b ⏳ → Phase 1c → Phase 2 → Phase 3 → Phase 4

---

## Agent Execution Framework

This plan is executed through a chapter-based agent system. See:
- `AGENT-PROMPT.md` — The reusable prompt for AI agents
- `chapters/INDEX.md` — Chapter index with status tracking
- `chapters/CH-01.md` through `chapters/CH-17.md` — Self-contained work orders
- `STATE.md` — Live mutable state tracker
- `BUILDERS-MANIFESTO.md` — Non-negotiable rules

**Estimated sessions**: ~48 agent sessions to complete all chapters
**Target timeline**: 7 days (~7 sessions/day)

---

## Related Documents

- [BUILDERS-MANIFESTO.md](BUILDERS-MANIFESTO.md) — Operating contract for builders
- [CHANGE-LOG.md](CHANGE-LOG.md) — Change and decision history
- ALIGNMENT-PLAN.md — 95-question alignment Q&A (see orchestra-archive for historical reference)
- ORCHESTRATION-FRAMEWORK.md — Kilo Code orchestration patterns (see orchestra-archive for historical reference)
- [devplane/README.md](devplane/README.md) — Dev Plane application docs
- [devplane/DEPLOY.md](devplane/DEPLOY.md) — Dev Plane deployment guide
