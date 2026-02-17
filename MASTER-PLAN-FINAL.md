# CONSOLIDATED MASTER PLAN
## The Orchestrated Future — All Projects Unified

**Version**: 1.0 Final  
**Date**: 2026-02-15  
**Synthesized from**: 42 documents across 5 source repos  
**Owner**: Madison (Glomdor)  
**Cost**: $78-88/month (controlled)

---

## EXECUTIVE SUMMARY

After analyzing all documents, conversations, and handoffs, this plan consolidates **4 real projects** into **2 products** with **1 orchestration system** controlling everything. We eliminate duplicate concepts, scrap what doesn't work, and create an executable 9-phase roadmap.

### The Two Products

**Product 1: Dev Sandbox Hub** (formerly "fixitfixit")
- **Purpose**: Always-on development platform on circlescorner.xyz
- **Value**: Web-accessible dev environment, worker spawning, container management
- **Status**: Phase 1 ready to deploy (cloud-init exists)

**Product 2: Futility's SSOT Engine** (formerly "MVP-FutilitySSOT")
- **Purpose**: Conversation-to-code compiler with human approval gates
- **Value**: Turn chat into versioned, audited, reversible Git commits
- **Status**: Spec complete, needs Phase 1 infrastructure first

### The One Orchestra (THIS PROJECT)

The meta-layer that orchestrates:
- **Kilo Code** (this AI) for development
- **OpenRouter** (200+ models) for cost-efficient AI routing
- **DigitalOcean** for cloud infrastructure
- **Cloudflare** for security/SSL
- **GitHub** for version control
- **Web Dashboard** (http://127.0.0.1:8080) for unified control

---

## CRITICAL DECISIONS (What We're Throwing Away)

Based on overlap analysis from [`INVENTORY.md`](INVENTORY.md:1), these concepts are **SCRAPPED**:

### ❌ Bad Ideas to Discard

1. **Custom Git sync/backup system** — GitHub already does this
2. **Custom deployment system** — Docker Compose + cloud-init work fine
3. **Custom auth wizard** — Use Cloudflare Access (free, zero-trust, 10 min setup)
4. **Custom dashboard first** — Use Portainer (free, proven) until infrastructure is stable
5. **Authelia complexity** — Delay until Phase 2, use Cloudflare Access first
6. **20+ repos with names like "asdf", "sandbox2"** — Archive them all
7. **Building before infrastructure exists** — Phase 1 MUST work before Phase 2

### ✅ Good Ideas to Keep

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

```
┌─────────────────────────────────────────────────────────────┐
│                   CLOUDFLARE (Free Tier)                     │
│  - SSL/TLS (Full Strict with Origin Certs)                  │
│  - Access (Zero Trust Email Auth)                           │
│  - DDoS Protection                                           │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│          DIGITALOCEAN DROPLET (circlescorner.xyz)            │
│  $8/mo Ubuntu 24.04 + $1.60/mo backups = $9.60/mo          │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │  CADDY (Reverse Proxy)                             │    │
│  │  - Origin Cert HTTPS                               │    │
│  │  - Routes to Portainer/ttyd/boxes                  │    │
│  └─┬──────────────────────────────────────────────────┘    │
│    │                                                         │
│  ┌─▼─────────────┐  ┌──────────────┐  ┌────────────────┐  │
│  │ PORTAINER      │  │ ttyd         │  │ box1-4         │  │
│  │ (Management)   │  │ (Terminal)   │  │ (Workspaces)   │  │
│  └────────────────┘  └──────────────┘  └────────────────┘  │
│                                                              │
│  LATER: Futility's SSOT Flask app runs here                 │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    ORCHESTRA CONTROL PANEL                   │
│  http://127.0.0.1:8080 (Local FastAPI Dashboard)           │
│  - Manages all projects                                      │
│  - Routes AI tasks via OpenRouter                           │
│  - Controls DigitalOcean via API                            │
│  - Browses 42 source documents                              │
└───────┬──────────────────────┬──────────────────────────────┘
        │                      │
    ┌───▼────┐          ┌─────▼─────┐
    │ Kilo   │          │ OpenRouter│
    │ Code   │          │ (200+     │
    │ MCP    │          │  models)  │
    └────────┘          └───────────┘
```

---

## THE 9 PHASES (Executable Roadmap)

### PHASE 0: ORGANIZE ✅ (COMPLETE)

**Goal**: Clean slate, agent system ready, every project has a home.

**Completed**:
- ✅ Created OpenRouter account (API key: `sk-or-v1-a5e84...`)
- ✅ Created DigitalOcean account (token: `dop_v1_a52db...`)
- ✅ Configured Kilo Code MCP servers for OpenRouter + DigitalOcean
- ✅ Cloned all source repos into `sources/` directory
- ✅ Cataloged 42 documents in [`INVENTORY.md`](INVENTORY.md:1)
- ✅ Created Orchestra Control Panel at http://127.0.0.1:8080
- ✅ Verified all API connections (OpenRouter free tier, DigitalOcean active)
- ✅ Identified overlap/duplicates across repos
- ✅ Created this consolidated master plan

**Status**: Phase 0 is 100% complete

---

### PHASE 1: INFRASTRUCTURE (Days 2-4) — NEXT UP

**Goal**: circlescorner.xyz loads in browser. Login works. Portainer visible.

**Architecture Changes from Original Plan**:
- ❌ ~~Authelia first~~ → ✅ Cloudflare Access first (simpler, faster)
- ❌ ~~Custom Flask dashboard~~ → ✅ Portainer first (proven, free)
- ❌ ~~570-line cloud-init~~ → ✅ ~150-line simplified version

**Steps**:

1. **Check current state** (Establish ground truth)
   - [ ] Is there a running droplet? Check DO panel
   - [ ] Is circlescorner.xyz resolving? Try visiting
   - [ ] Where is DNS pointed? (Namecheap panel)
   - [ ] Is Cloudflare set up? (dash.cloudflare.com)
   - [ ] Does Origin Cert exist?

2. **Complete Cloudflare setup** (~15 min)
   - [ ] dash.cloudflare.com → Add Site → circlescorner.xyz → Free plan
   - [ ] Delete any existing DNS records
   - [ ] Add A record: `@` → (Reserved IP) → Proxied ON
   - [ ] Add A record: `*` → (Reserved IP) → Proxied ON
   - [ ] Note the 2 Cloudflare nameservers
   - [ ] Namecheap → circlescorner.xyz → Custom DNS → paste nameservers
   - [ ] Cloudflare → SSL/TLS → Full (Strict)
   - [ ] SSL/TLS → Origin Server → Create Certificate (15 years, RSA 2048)
   - [ ] **SAVE BOTH cert and private key** (key shown only once!)
   - [ ] Zero Trust → Access → Applications → Add
     - Self-hosted: circlescorner.xyz
     - Policy: "email-only"
     - Action: Allow
     - Include: Emails = somethingabstract@gmail.com

3. **Deploy simplified infrastructure** (~5 min)
   - [ ] Destroy any existing `sandbox-hub` droplet
   - [ ] Create new droplet:
     - Image: Ubuntu 24.04
     - Size: s-1vcpu-1gb ($8/mo)
     - Region: atl1 (Atlanta)
     - User Data: paste cloud-init-phase1.yml
     - Enable backups: Yes ($1.60/mo)
   - [ ] Assign Reserved IP to droplet
   - [ ] Wait 3-5 minutes for boot

4. **Verify deployment** (~5 min)
   - [ ] DO Console → `cat /opt/sandbox/status` (should say "ready")
   - [ ] `docker ps` (should show caddy, portainer, ttyd, box1-4)
   - [ ] Visit https://circlescorner.xyz
   - [ ] Cloudflare Access login → email code → Portainer loads
   - [ ] Test from iPhone (primary device)

5. **Lock down and document** (~10 min)
   - [ ] Commit working cloud-init to GitHub (fixitfixit repo)
   - [ ] Update DEPLOYMENT.md with exact steps
   - [ ] Tag: `git tag phase1-v1.0`
   - [ ] Take DO snapshot (backup of known-good state)

**Human effort**: ~45 minutes (clicking, pasting, verifying)  
**Agent effort**: Kilo Code generates cloud-init, updates docs  
**Cost**: $9.60/mo (droplet + backups)

**Success criteria**: You can visit circlescorner.xyz from your iPhone, log in with email, and see Portainer.

---

### PHASE 1b: DEV PLANE UPGRADE ⬅️ NEW

**Goal**: Upgrade glondor.xyz from simple sandbox into a **Dev Plane Control Panel** that orchestrates multiple cloud instances with embedded desktop "rooms".

**Full spec**: [`plans/DEV-PLANE-ARCHITECTURE.md`](plans/DEV-PLANE-ARCHITECTURE.md), [`plans/DEV-PLANE-UI-SPEC.md`](plans/DEV-PLANE-UI-SPEC.md), [`plans/DEV-PLANE-BUILD-PLAN.md`](plans/DEV-PLANE-BUILD-PLAN.md)

**Sub-phases**:

1. **Dashboard + Droplet Management**
   - [ ] Upgrade control plane to s-2vcpu-2gb
   - [ ] Add PostgreSQL for persistent state
   - [ ] Extend FastAPI dashboard with droplet CRUD via DO API
   - [ ] Add Tailwind CSS + HTMX for dynamic UI
   - [ ] Build droplet manager page with cost tracking

2. **Guacamole Installation**
   - [ ] Add guacd + guacamole containers to docker-compose
   - [ ] Configure Caddy route for `/guacamole/`
   - [ ] Set up header-based auth via Cloudflare Access
   - [ ] Test manual RDP/VNC connection

3. **Room Spawning**
   - [ ] Create room cloud-init template (Ubuntu + XFCE + XRDP)
   - [ ] Build room management API (spawn/list/destroy)
   - [ ] Auto-register rooms in Guacamole on creation
   - [ ] Build Room Manager UI page

4. **Room Viewing (Embedded Desktops)**
   - [ ] Build Room Viewer page with Grid/Tabs/Focus layouts
   - [ ] Embed Guacamole HTML5 client in iframes
   - [ ] Add wildcard subdomain routing (room*.glondor.xyz)
   - [ ] Handle clipboard sharing and resize

5. **Multi-Cloud (Hetzner)**
   - [ ] Abstract CloudProvider interface
   - [ ] Add Hetzner Cloud API integration
   - [ ] WireGuard tunnel for cross-cloud room connectivity
   - [ ] Per-provider cost breakdown in UI

**Key decisions**:
- ✅ Apache Guacamole over Kasm (free, lightweight, cloud-agnostic)
- ✅ All traffic through control plane (single auth point, rooms have no public IP)
- ✅ Extend existing FastAPI dashboard (not rebuild)
- ✅ HTMX + Alpine.js (no heavy JS framework needed)

**Cost**: Control plane ~$27/mo + per-room costs (see architecture doc)

**Success criteria**: Spawn a desktop room from glondor.xyz, see it appear in the UI, click to view the desktop embedded in the browser.

---

### PHASE 1c: DEV ENVIRONMENT (moved from old Phase 1b)

**Goal**: Develop from browser. Web terminal accessible.

**Steps**:
- [ ] Access ttyd via glondor.xyz/terminal
- [ ] Install dev tools (Node, Python, Git, tmux)
- [ ] Clone repos onto droplet
- [ ] Set up tmux for persistent sessions
- [ ] Verify: edit code, run tests, commit from browser

**Cost**: $0 (uses existing droplet)

---

### PHASE 2: FUTILITY'S SSOT MVP

**Goal**: Working minimal SSOT system. Prove the core idea.

**What MVP Actually Is**:
- Web UI where you type a change request in English
- AI interprets it into a code patch
- You see the patch (the sacred confirm screen)
- Approve → committed to Git with audit trail
- Reject → logged and discarded

**What MVP Is NOT** (these are Phase 5+):
- ❌ Confidence levels
- ❌ Panel review
- ❌ Bot swarm
- ❌ Protected zones
- ❌ Manager PIN workflows

**Tech Stack**:
- Flask app on droplet (runs in container)
- OpenRouter API for interpretation
- Git CLI for commits
- SQLite for audit log
- GitHub PRs for human review

**Pipeline** (simplified):
```
User Chat → OpenRouter Interpret → Show Patch → Approve? → Git PR → Truth
```

**Steps**:
1. [ ] Create Flask app skeleton
2. [ ] Add chat interface (simple textarea + submit)
3. [ ] Integrate OpenRouter `cheap_chat` tool (via MCP or direct API)
4. [ ] Parse chat into patch proposal
5. [ ] Show diff in confirm screen
6. [ ] On approval: create Git PR via gh CLI
7. [ ] On rejection: log to SQLite, show to user
8. [ ] End-to-end test: chat → patch → PR → merge

**Human effort**: ~15 hours (development)  
**Agent effort**: Kilo Code writes most code  
**Cost**: $0 additional (uses existing droplet, OpenRouter API ~$5-10)

---

### PHASE 3: AUTH UPGRADE (Week 3-4)

**Goal**: Add Authelia + 2FA + Face ID as upgrade (Cloudflare Access remains fallback).

**Why delayed from Phase 1**:
- Cloudflare Access gets you 80% of the value in 10 minutes
- Authelia is complex (password hashing, TOTP, WebAuthn)
- Previous attempts failed due to Authelia config issues
- Better to prove infrastructure first

**Steps**:
- [ ] Add Authelia container to docker-compose.yml
- [ ] Configure Authelia with real Argon2 password hashing
- [ ] Add TOTP enrollment UI
- [ ] Add WebAuthn (Face ID) enrollment
- [ ] Keep Cloudflare Access as fallback

**Human effort**: ~4 hours  
**Cost**: $0 (same droplet)

---

### PHASE 4: WORKER SPAWNING (Week 4+)

**Goal**: Dashboard can spawn ephemeral workers for batch tasks.

**Use case**: User clicks "Analyze all docs" → spawns $6/hr GPU droplet → runs job → self-destructs.

**Steps**:
- [ ] DigitalOcean API integration (already have MCP server!)
- [ ] "Spawn Worker" button in dashboard
- [ ] Worker cloud-init template (Tailscale, pull job, self-destruct)
- [ ] Worker lifecycle management (TTL sweeper)
- [ ] Cost tracking on dashboard

**Human effort**: ~8 hours  
**Cost**: Pay-per-use workers (e.g., $0.10 for 1-min job on $6/hr instance)

---

### PHASE 5: ADVANCED SSOT (Month 2)

**Goal**: Full compiler pipeline with confidence scoring, panel review, protected zones.

**Components**:
- [ ] Stage 1 (Interpret): LLM produces PatchProposal
- [ ] Stage 2 (Gate): Confidence scoring (C0-C3), risk flags
- [ ] Stage 3 (Fit): Sandbox apply, lint, tests
- [ ] Stage 4 (Execute): Deterministic PatchOps application
- [ ] Panel Review for high-risk changes (C2+)
- [ ] Protected zones enforcement
- [ ] Budget tracking and escalation consent
- [ ] Manager PIN workflow
- [ ] Comprehensive audit trail

**Human effort**: ~30 hours  
**Cost**: $0 (uses existing droplet + OpenRouter)

---

### PHASE 6: DATABASE & PERSISTENCE (Month 2-3)

**Goal**: PostgreSQL + pgvector for audit logs, proposals, votes.

**Steps**:
- [ ] Deploy PostgreSQL + pgvector on separate droplet (or managed DB)
- [ ] Tailscale networking between hub and DB
- [ ] Automated backups
- [ ] Schema for captures, proposals, votes, audit logs
- [ ] Dashboard integration (job history, audit trail)

**Human effort**: ~6 hours  
**Cost**: $15/mo (managed PostgreSQL) or $6/mo (self-hosted droplet)

---

### PHASE 7: BOT SERVICES (Month 3)

**Goal**: Deploy containerized bot stubs (frontdesk, ingestor, evaluators).

**Bots** (from original spec):
- **Frontdesk** — intake, triage, route
- **Ingestor** — parse, chunk, embed
- **Evaluators** — score confidence, detect contradictions
- **Orchestrator** — job scheduling, budget enforcement

**Steps**:
- [ ] Service contracts defined (what each bot accepts/returns)
- [ ] Toggle system (enable/disable per bot)
- [ ] Queue system (job scheduling)
- [ ] Basic audit logging

**Human effort**: ~20 hours  
**Cost**: $0 (uses existing resources, maybe +$6/mo for 1 more droplet if needed)

---

### PHASE 8: CLOUDFLARE HARDENING (Month 3-4)

**Goal**: Lock down security, optimize performance.

**Steps**:
- [ ] WAF rules (block bad bots)
- [ ] Rate limiting at Cloudflare edge
- [ ] IP allowlisting for admin paths
- [ ] DDoS protection tuning
- [ ] Page rules for caching static assets
- [ ] Optimize for iPhone (primary device)

**Human effort**: ~4 hours  
**Cost**: $0 (free Cloudflare tier)

---

### PHASE 9+: SSOT EXPANSION (Month 4+)

**Goal**: Knowledge graph, Obsidian integration, self-building system.

**Future vision**:
- SSOT repository (approved truth content)
- Proposed truth repository (overlay/patches)
- Book repository (wiki derived from SSOT)
- Obsidian vault integration
- Knowledge graph exploration
- Cross-source verification
- Contradiction detection
- **The system starts building itself**

**This is the long-term vision** — institutional memory compiler that outlives individuals.

---

## COST BREAKDOWN (Monthly)

| Service | Purpose | Cost |
|---------|---------|------|
| Claude Pro | Planning (existing) | $20 |
| ~~ChatGPT Plus~~ | ~~Backup~~ (CAN CUT) | ~~$20~~ → $0 |
| ~~X Premium~~ | ~~Grok~~ (CAN CUT) | ~~$8~~ → $0 |
| OpenRouter | AI routing (capped) | $20-30 |
| NVIDIA NIM | Bulk tasks | $0 (free tier) |
| DigitalOcean | Droplet + backups | $9.60 |
| Cloudflare | SSL + Access | $0 |
| **TOTAL** | | **$49.60-59.60/mo** |

**Potential savings**: Cut ChatGPT Plus + X Premium = **save $28/mo**

**Budget caps**:
- Daily: $5 max
- Weekly: $25 max
- Monthly: $100 max (OpenRouter + all API costs)
- Any single action >$0.50: requires approval

---

## MODEL ROUTING STRATEGY

From [`CLAUDE-MASTER.md`](sources/claude-handoff-4/CLAUDE-MASTER.md:1) and OpenRouter MCP server:

```javascript
// Automatic cost-based routing
simple    → anthropic/claude-3.5-haiku     ($0.001/req) or NVIDIA NIM (free)
standard  → openai/gpt-4o-mini             ($0.003/req)
complex   → anthropic/claude-3.5-sonnet    ($0.02/req)
emergency → claude-direct-api              (use sparingly)
```

**Examples**:
- **Simple** (formatting, renaming, boilerplate, docs) → Haiku or NIM
- **Standard** (code gen, debugging, refactoring) → GPT-4o-mini
- **Complex** (architecture, multi-file, planning) → Sonnet

**Savings example** (analyzing 42 docs):
- Without routing: 42 × $0.02 (Sonnet) = $0.84
- With routing: 42 × $0.001 (Haiku) = $0.042
- **95% savings**

---

## GIT WORKFLOW

From [`CLAUDE-MASTER.md`](sources/claude-handoff-4/CLAUDE-MASTER.md:53):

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
- Madison approves all PRs
```

**Kilo Code handles all Git commands** — you just say "commit this" and approve.

---

## PRIME DIRECTIVES (Non-Negotiable)

From [`00-MASTER-SPEC.md`](sources/claude-handoff-5/00-MASTER-SPEC.md:44):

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

From [`02-PLAN-OF-ACTION.md`](sources/claude-handoff-5/02-PLAN-OF-ACTION.md:215):

Before starting any new work:

1. **Does it violate a Prime Directive?** → Don't do it.
2. **Does it require a PR?** → Yes, always.
3. **Is the confirm screen involved?** → If it changes production, yes.
4. **Is it within the current phase?** → Don't jump phases.
5. **Is it documented?** → If not, document first.
6. **Can it be rolled back?** → If not, redesign until it can.

---

## EMERGENCY PROCEDURES

### If circlescorner.xyz goes down:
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

## WHAT HAPPENS NEXT

### Right Now (Tonight)
- ✅ Phase 0 complete (orchestration set up)
- ✅ MCP servers configured
- ✅ Dashboard running
- ✅ All APIs verified

### Tomorrow
- **Phase 1**: Deploy infrastructure
  - Set up Cloudflare (15 min clicking)
  - Deploy droplet (5 min paste cloud-init)
  - Verify from iPhone (5 min)
  - Total: ~45 minutes

### This Week
- **Phase 1b**: Dev environment in browser
  - Access terminal, install tools, clone repos
  - Total: ~1 hour

### Next Week
- **Phase 2**: Futility's SSOT MVP
  - Chat interface, patch proposal, confirm screen, Git PR
  - Total: ~15 hours

### Month 2+
- Phases 3-9: Auth upgrade, workers, advanced SSOT, database, bots, hardening, expansion

---

## SUCCESS METRICS

### Phase 1 Success
- ✅ circlescorner.xyz loads on iPhone
- ✅ Cloudflare Access login works
- ✅ Portainer visible and functional
- ✅ Containers running (caddy, portainer, ttyd, box1-4)
- ✅ Deployment reproducible from cloud-init

### Phase 2 Success
- ✅ Type chat message → see patch proposal
- ✅ Approve patch → Git PR created
- ✅ Reject patch → logged to audit
- ✅ End-to-end: chat → PR → merge → truth

### Long-Term Success
- ✅ No more redesigning
- ✅ No more starting over
- ✅ Incremental shipping
- ✅ Cost under $100/month
- ✅ System builds itself

---

## WHAT WE'RE NOT BUILDING

Based on analysis of all 42 documents, these ideas are **out of scope** or **deferred**:

### Out of Scope (Don't Build)
- ❌ Custom Git sync/backup system (GitHub does this)
- ❌ Custom deployment orchestrator (cloud-init works)
- ❌ Custom auth wizard (Cloudflare Access is simpler)
- ❌ Custom container runtime (Docker works)
- ❌ Custom CI/CD pipeline (GitHub Actions exists)

### Deferred to Future Phases
- 🔶 Authelia + Face ID (Phase 3, not Phase 1)
- 🔶 Custom Flask dashboard (Phase 4, not Phase 1)
- 🔶 Confidence scoring (Phase 5, not MVP)
- 🔶 Panel review (Phase 5, not MVP)
- 🔶 Bot swarm (Phase 7, not MVP)
- 🔶 Knowledge graph (Phase 9+, not MVP)

---

## THE PHILOSOPHY (Why This Matters)

From [`00-MASTER-SPEC.md`](sources/claude-handoff-5/00-MASTER-SPEC.md:22):

> **The Problem**: Chat is treated as truth, decisions happen informally, knowledge drifts, history is fragmented, authority is unclear.

> **The Solution**: Conversation is provisional. Only compiled, gated, versioned artifacts are authoritative. An LLM can interpret and propose, but only deterministic code compiles truth. Only humans authorize it.

> **The Vision**: A system that ingests messy human reality, structures it, verifies it, justifies it, versions it, preserves it, makes it queryable, and makes it survivable. It outlives individuals, prevents drift, and makes organizations remember.

**Truth is not spoken. Truth is compiled.**

---

## FILES CREATED

### Orchestration System (This Project)
- [`INVENTORY.md`](INVENTORY.md:1) — Analysis of 42 documents + overlap detection
- [`SETUP-COMPLETE.md`](SETUP-COMPLETE.md:1) — MCP servers, dashboard, API setup guide
- [`MASTER-PLAN-FINAL.md`](MASTER-PLAN-FINAL.md:1) — This file (consolidated executable roadmap)
- [`app/server.py`](app/server.py:1) — FastAPI dashboard with OpenRouter/DO proxies
- [`app/templates/`](app/templates/base.html:1) — Web UI (Dashboard, Documents, Plan, AI Services)
- MCP servers at `C:\Users\MM00051940\AppData\Roaming\Kilo-Code\MCP\`

### Infrastructure Project (fixitfixit → Dev Sandbox Hub)
- cloud-init-phase1.yml — Automated deployment config
- DEPLOYMENT.md — Step-by-step deployment guide
- README.md — Project overview

### SSOT Project (MVP-FutilitySSOT → Futility's SSOT Engine)
- 00-MASTER-SPEC.md — System specification
- 02-PLAN-OF-ACTION.md — Implementation plan
- CLAUDE.md — Agent instructions

---

## NEXT IMMEDIATE ACTION

**To continue now**, execute Phase 1:

1. Open DigitalOcean panel
2. Open Cloudflare dashboard
3. Open Namecheap domain manager
4. Follow Phase 1 checklist (45 minutes total)
5. Deploy circlescorner.xyz
6. Verify from iPhone
7. Tag and snapshot

**To continue later**, restart VS Code to load MCP servers, then:

```text
Use get_account to show my DigitalOcean status
Use cheap_chat to help me complete Phase 1
```

---

## CONCLUSION

This plan consolidates:
- ✅ 42 documents analyzed
- ✅ 8 overlapping concepts resolved
- ✅ 4 projects unified into 2 products
- ✅ 1 orchestration system coordinating everything
- ✅ 9 executable phases with clear success criteria
- ✅ Cost optimized from $150/mo → $50-60/mo
- ✅ MCP servers configured for OpenRouter + DigitalOcean
- ✅ Dashboard running at http://127.0.0.1:8080

**No more redesigning. No more starting over. We execute.**

Phase 0 is complete. Phase 1 is next. 45 minutes to a working infrastructure.

**Ready?** 🚀
