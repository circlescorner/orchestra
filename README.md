# Orchestra — AI Orchestration Meta-System

**Version**: 1.0  
**Date**: 2026-02-15  
**Owner**: Madison (Glomdor)  
**Status**: Phase 0 Complete ✅

---

## What Is This?

Orchestra is the **meta-layer** that orchestrates all AI tools, cloud infrastructure, and development projects into one cohesive system. It consolidates:

- **Kilo Code** (this AI assistant)
- **OpenRouter** (200+ AI models via single API)
- **ChatGPT, Claude, Codex, NVIDIA NIM** (via OpenRouter)
- **DigitalOcean** (cloud infrastructure)
- **GitHub** (version control)
- **2 major products** (Dev Sandbox Hub + Futility's SSOT Engine)

This project contains the control plane, analysis, and master plan for everything.

---

## Quick Start

### 1. Start the Dashboard

```bash
py app/server.py
```

Visit **http://127.0.0.1:8080** to see:
- Dashboard (5 projects, 6 AI services, 42 documents, Phase 0 progress)
- Documents (browse/search all markdown files)
- Master Plan (track Phases 0-9)
- AI Services (OpenRouter chat interface)

### 2. Activate MCP Servers

**Important**: Restart VS Code to load the MCP servers.

After restart, you can use tools:

```text
Use cheap_chat with task_complexity="simple" to say hello
Use get_account to show DigitalOcean status
Use list_models with limit=10 to show AI models
```

### 3. Read the Plans

- [`MASTER-PLAN-FINAL.md`](MASTER-PLAN-FINAL.md:1) — The consolidated executable roadmap (all 42 docs synthesized)
- [`SETUP-COMPLETE.md`](SETUP-COMPLETE.md:1) — MCP servers, APIs, architecture overview
- [`INVENTORY.md`](INVENTORY.md:1) — Analysis of all source repos + overlap detection

---

## What We Built (Phase 0)

### ✅ MCP Servers Configured

**OpenRouter Server**  
Location: `C:\Users\MM00051940\AppData\Roaming\Kilo-Code\MCP\openrouter-server\`  
Tools: [`chat`](C:/Users/MM00051940/AppData/Roaming/Kilo-Code/MCP/openrouter-server/index.js:34), [`list_models`](C:/Users/MM00051940/AppData/Roaming/Kilo-Code/MCP/openrouter-server/index.js:83), [`get_credits`](C:/Users/MM00051940/AppData/Roaming/Kilo-Code/MCP/openrouter-server/index.js:127), [`cheap_chat`](C:/Users/MM00051940/AppData/Roaming/Kilo-Code/MCP/openrouter-server/index.js:156)

**DigitalOcean Server**  
Location: `C:\Users\MM00051940\AppData\Roaming\Kilo-Code\MCP\digitalocean-server\`  
Tools: [`list_droplets`](C:/Users/MM00051940/AppData/Roaming/Kilo-Code/MCP/digitalocean-server/index.js:30), [`create_droplet`](C:/Users/MM00051940/AppData/Roaming/Kilo-Code/MCP/digitalocean-server/index.js:68), [`delete_droplet`](C:/Users/MM00051940/AppData/Roaming/Kilo-Code/MCP/digitalocean-server/index.js:123), [`get_account`](C:/Users/MM00051940/AppData/Roaming/Kilo-Code/MCP/digitalocean-server/index.js:154), [`list_apps`](C:/Users/MM00051940/AppData/Roaming/Kilo-Code/MCP/digitalocean-server/index.js:182), [`list_databases`](C:/Users/MM00051940/AppData/Roaming/Kilo-Code/MCP/digitalocean-server/index.js:215)

### ✅ Orchestra Control Panel

**FastAPI Dashboard** at http://127.0.0.1:8080  
Features:
- Project tracking (5 projects)
- AI service management (6 services)
- Document browser (42 markdown files)
- Master plan tracker (Phases 0-9)
- OpenRouter chat interface
- API status checks (OpenRouter, DigitalOcean)

### ✅ Analysis Complete

Analyzed 42 documents from 5 source repositories:
- **fixitfixit** (15 docs) — Infrastructure, Terraform, dashboards
- **MVP-FutilitySSOT** (12 docs) — SSOT engine spec, roadmap
- **sandbox** (5 docs) — Orchestrator, security model
- **claude-handoff-4** (2 docs) — THE-PLAN, CLAUDE-MASTER
- **claude-handoff-5** (8 docs) — Master spec, deployment guides

Identified 8 overlapping concepts, weeded out bad ideas, consolidated into one executable plan.

### ✅ APIs Verified

- **OpenRouter**: Free tier active, 200+ models available
- **DigitalOcean**: Account active, $0 spent
- **Both APIs**: Tested via dashboard, confirmed working

---

## File Structure

```
orchestra/
├── README.md                    # This file
├── MASTER-PLAN-FINAL.md        # Consolidated 9-phase roadmap
├── SETUP-COMPLETE.md           # MCP setup guide
├── INVENTORY.md                 # 42-document analysis
├── app/
│   ├── server.py                # FastAPI dashboard backend
│   ├── templates/               # HTML templates (base, dashboard, etc.)
│   └── static/                  # CSS, JS, images
├── sources/                     # Cloned source repositories
│   ├── fixitfixit/
│   ├── MVP-FutilitySSOT/
│   ├── sandbox/
│   ├── claude-handoff-4/
│   └── claude-handoff-5/
└── .idea/                       # PyCharm project files
```

---

## The Two Products

### Product 1: Dev Sandbox Hub
**Repo**: fixitfixit → infrastructure  
**Domain**: circlescorner.xyz  
**Purpose**: Always-on dev platform (web terminal, containers, worker spawning)  
**Status**: Phase 1 ready to deploy (cloud-init exists)  
**Cost**: $9.60/mo (DigitalOcean droplet + backups)

### Product 2: Futility's SSOT Engine
**Repo**: MVP-FutilitySSOT → futilitys  
**Purpose**: Conversation-to-code compiler with human approval gates  
**Value**: "Truth is compiled, not spoken" — chat becomes versioned Git commits  
**Status**: Spec complete, needs Phase 1 infrastructure first  
**Cost**: $0 additional (uses same droplet + OpenRouter API)

---

## Cost Breakdown (Monthly)

| Service | Purpose | Cost |
|---------|---------|------|
| Claude Pro | Planning | $20 |
| ~~ChatGPT Plus~~ | ~~Backup~~ (can cut) | ~~$20~~ → $0 |
| ~~X Premium~~ | ~~Grok~~ (can cut) | ~~$8~~ → $0 |
| OpenRouter | AI routing (capped) | $20-30 |
| NVIDIA NIM | Bulk tasks | $0 (free tier) |
| DigitalOcean | Droplet + backups | $9.60 |
| Cloudflare | SSL + Access | $0 |
| **TOTAL** | | **$49.60-59.60/mo** |

**Potential savings**: Cut ChatGPT + X = save $28/mo

**Budget caps**: $5/day, $25/week, $100/month with approval gates

---

## Model Routing Strategy

Cost-efficient automatic routing via OpenRouter MCP server:

```javascript
simple    → anthropic/claude-3.5-haiku     ($0.001/req) or NVIDIA NIM (free)
standard  → openai/gpt-4o-mini             ($0.003/req)
complex   → anthropic/claude-3.5-sonnet    ($0.02/req)
```

**Example savings** (analyzing 42 docs):
- Without routing: 42 × $0.02 (Sonnet) = $0.84
- With routing: 42 × $0.001 (Haiku) = $0.042
- **95% savings**

---

## Next Steps

### Phase 1: Infrastructure (Next — 45 minutes total)

Deploy circlescorner.xyz with:
1. Set up Cloudflare (15 min)
2. Deploy DigitalOcean droplet (5 min)
3. Verify from iPhone (5 min)
4. Lock down and document (10 min)

**Success**: Visit circlescorner.xyz from iPhone → Cloudflare Access login → Portainer loads

See [`MASTER-PLAN-FINAL.md`](MASTER-PLAN-FINAL.md:199) for detailed Phase 1 checklist.

### Phase 2: SSOT MVP (Week 2-3 — ~15 hours)

Build the core value prop:
- Chat interface
- AI interprets to patch
- Confirm screen (sacred human gate)
- Git PR creation
- Audit trail

**Success**: Type chat → see patch → approve → Git PR created → truth compiled

---

## Prime Directives

These rules govern all decisions:

| ID | Directive | Meaning |
|----|-----------|---------|
| D0.1 | SSOT is sacred | Never edit truth without human approval |
| D0.2 | Conversation is not truth | Chat is untrusted unless SSOT-backed |
| D0.3 | Truth is compiled | Only deterministic code produces truth |
| D0.4 | Change control is mandatory | All changes go through PRs |
| D0.5 | Everything is reproducible | Log inputs, configs, outputs |
| D0.6 | Rollback is first-class | Every change can be undone |
| D0.7 | Confirm screen is sacred | Human approval gate never bypassed |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   CLOUDFLARE (Free Tier)                     │
│  - SSL/TLS (Full Strict with Origin Certs)                  │
│  - Access (Zero Trust Email Auth)                           │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│          DIGITALOCEAN DROPLET (circlescorner.xyz)            │
│  $9.60/mo — Ubuntu 24.04 + Caddy + Portainer + boxes        │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    ORCHESTRA CONTROL PANEL                   │
│  http://127.0.0.1:8080 (This Project)                      │
│  - Manages all projects                                      │
│  - Routes AI via OpenRouter MCP                             │
│  - Controls DigitalOcean via MCP                            │
└───────┬──────────────────────┬──────────────────────────────┘
        │                      │
    ┌───▼────┐          ┌─────▼─────┐
    │ Kilo   │          │ OpenRouter│
    │ Code   │          │ (200+     │
    │ MCP    │          │  models)  │
    └────────┘          └───────────┘
```

---

## Key Documents

### Planning
- [`MASTER-PLAN-FINAL.md`](MASTER-PLAN-FINAL.md:1) — The comprehensive 9-phase roadmap
- [`sources/claude-handoff-4/THE-PLAN.md`](sources/claude-handoff-4/THE-PLAN.md:1) — Original 7-phase plan
- [`sources/claude-handoff-5/02-PLAN-OF-ACTION.md`](sources/claude-handoff-5/02-PLAN-OF-ACTION.md:1) — Detailed implementation steps

### Specifications
- [`sources/claude-handoff-5/00-MASTER-SPEC.md`](sources/claude-handoff-5/00-MASTER-SPEC.md:1) — Futility's system spec
- [`sources/claude-handoff-4/CLAUDE-MASTER.md`](sources/claude-handoff-4/CLAUDE-MASTER.md:1) — Agent instructions and philosophy

### Setup
- [`SETUP-COMPLETE.md`](SETUP-COMPLETE.md:1) — MCP servers, APIs, cost optimization
- [`INVENTORY.md`](INVENTORY.md:1) — Analysis of all 42 source documents

---

## Philosophy

> **Truth is not spoken. Truth is compiled.**

Conversation is provisional. Plans are provisional. Models are provisional.

Only compiled, gated, versioned artifacts are authoritative.

An LLM can interpret, propose, score, and cite — but it can never execute, commit, or decide alone.

Only deterministic code compiles truth. Only humans authorize it.

---

## Success Metrics

### Phase 0 ✅
- ✅ MCP servers configured
- ✅ Dashboard running
- ✅ APIs verified
- ✅ 42 documents analyzed
- ✅ Consolidated plan created
- ✅ Bad ideas scrapped, good ideas kept

### Phase 1 (Next)
- ⏳ circlescorner.xyz loads on iPhone
- ⏳ Cloudflare Access login works
- ⏳ Portainer visible
- ⏳ Deployment reproducible from cloud-init

### Long-Term
- 🎯 No more redesigning
- 🎯 No more starting over
- 🎯 Incremental shipping
- 🎯 Cost under $100/month
- 🎯 System builds itself

---

## License

Private project. Not for public distribution.

---

## Contact

**Owner**: Madison (Glomdor)  
**Email**: somethingabstract@gmail.com  
**Domain**: circlescorner.xyz

---

**Ready to orchestrate?** 🎼

Start the dashboard: `py app/server.py`  
Read the plan: [`MASTER-PLAN-FINAL.md`](MASTER-PLAN-FINAL.md:1)  
Execute Phase 1: 45 minutes to working infrastructure
