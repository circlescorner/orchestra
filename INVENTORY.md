# Orchestra — Source Inventory & Consolidation Plan

**Created**: 2026-02-15
**Purpose**: Catalog everything across all repos, identify overlaps/conflicts, and prepare for consolidation into one executable plan.

---

## Source Repositories

| Repo | URL | Primary Purpose | Status |
|------|-----|-----------------|--------|
| **fixitfixit** | github.com/circlescorner/fixitfixit | Dev Sandbox infrastructure (DigitalOcean hub + workers) | Has code, docs, terraform — most mature infra |
| **MVP-FutilitySSOT** | github.com/circlescorner/MVP-FutilitySSOT | Factory knowledge management SSOT engine | Has spec, install script, roadmap — most mature product vision |
| **sandbox** | github.com/circlescorner/sandbox | Secure sandbox network with orchestrator | Has FastAPI orchestrator, Docker isolation — most mature orchestration code |

---

## What Each Repo Contains

### fixitfixit (Dev Sandbox)
- **Infrastructure**: Terraform for DigitalOcean (VPC, firewall, DNS, droplets)
- **Dashboard**: Flask web app for container/droplet management
- **Auth**: Authelia with TOTP (WebAuthn planned)
- **Proxy**: Caddy with auto-HTTPS
- **Docs**: 8 detailed architecture/operations documents
- **Key decisions**: 27+ logged architectural decisions
- **Domain**: circlescorner.xyz
- **Budget**: $85/month target

### MVP-FutilitySSOT (SSOT Engine)
- **Spec**: Complete v4.0 specification (MASTER.md — 600 lines)
- **Pipeline**: Capture → Verify → Publish → Access
- **AI Integration**: Tiered escalation (Tier 0 local → Tier 1 cheap API → Tier 2 capable API)
- **Install script**: 65KB automated setup wizard
- **Roadmap**: 13 phases from infrastructure to stress testing
- **Principles**: 12 non-negotiable rules for system behavior
- **Target users**: Factory mechanics (grumpy, 5-second patience)

### sandbox (Secure Sandbox Network)
- **Orchestrator**: FastAPI control panel with TOTP 2FA
- **Docker isolation**: 4 containers (3 empty Alpine + 1 LLM runner)
- **Network security**: isolated_net (no internet) + llm_net (RunPod only)
- **Droplet lifecycle**: Spawn/kill sandbox droplets from snapshots
- **Web terminal**: ttyd proxied through Caddy

---

## Overlap Analysis

### DUPLICATED CONCEPTS (need to merge)

| Concept | fixitfixit | sandbox | MVP-SSOT | Resolution Needed |
|---------|-----------|---------|----------|-------------------|
| Orchestrator droplet | Hub droplet ($6/mo) | Orchestrator droplet ($6/mo) | Control plane (~$12/mo) | **ONE hub to rule them all** |
| Auth system | Authelia + TOTP | Custom TOTP (FastAPI) | PIN auth | **Standardize on one** |
| Reverse proxy | Caddy | Caddy | Caddy (via install.sh) | ✅ Already aligned |
| Container management | Docker Compose (4 boxes) | Docker Compose (4 containers) | Docker (sandbox) | **Merge container strategy** |
| VPC networking | 10.100.0.0/16 | 10.116.0.0/20 | N/A | **Pick one VPC range** |
| Domain | circlescorner.xyz | circlescorner.xyz | circlescorner.xyz | ✅ Already aligned |
| Cloud provider | DigitalOcean | DigitalOcean | DigitalOcean | ✅ Already aligned |
| Dashboard | Flask web UI | FastAPI web UI | Node.js web UI | **Pick one framework** |

### COMPLEMENTARY CONCEPTS (fold together)

| From fixitfixit | From sandbox | From MVP-SSOT |
|----------------|-------------|---------------|
| Infrastructure-as-code (Terraform) | Runtime orchestration (FastAPI) | Application logic (SSOT pipeline) |
| Droplet provisioning | Container isolation | Knowledge management |
| Config versioning | Security model | Verification workflow |
| Cost management | Network policies | AI escalation tiers |

### CONFLICTING CONCEPTS (need decisions)

1. **Dashboard framework**: Flask (fixitfixit) vs FastAPI (sandbox) vs Node.js (MVP-SSOT)
   - **Recommendation**: FastAPI — async, modern, already has auth + droplet management
   
2. **Auth approach**: Authelia (fixitfixit) vs Custom TOTP (sandbox) vs PIN (MVP-SSOT)
   - **Recommendation**: Start with custom TOTP (sandbox), migrate to Authelia when multi-user needed
   
3. **VPC range**: 10.100.0.0/16 vs 10.116.0.0/20
   - **Recommendation**: 10.116.0.0/20 (sandbox) — smaller, more secure, DO default

4. **Hub size**: $6/mo 1vCPU/1GB vs $12/mo 2GB
   - **Recommendation**: $12/mo 2GB — needs to run Caddy + auth + dashboard + SSOT control plane

---

## The Two Products

After reading everything, there are actually **two distinct products** here:

### Product 1: Dev Sandbox Platform
**What**: Personal cloud development environment
**Who**: You (the developer)
**Why**: No local hardware, work from iPhone, spin up/down compute on demand
**Repos**: fixitfixit + sandbox (merge these)

### Product 2: Futility's SSOT Engine  
**What**: Factory knowledge management system
**Who**: Mechanics at your factory
**Why**: Capture tribal knowledge, verify it, make it searchable
**Repo**: MVP-FutilitySSOT

### The Connection
Product 1 (Dev Sandbox) is the **platform** you build Product 2 (SSOT) on.
The sandbox is your development environment. The SSOT is what you're developing.

---

## AI Services Integration Plan

You mentioned wanting to orchestrate: Kilo Code, OpenRouter, ChatGPT, Codex, NVIDIA NIM, Claude Code, DigitalOcean.

Here's how each maps to the system:

| Service | Role in System | Integration Method |
|---------|---------------|-------------------|
| **Kilo Code** | Orchestrator — coordinates all work | Already running (this is me) |
| **OpenRouter** | Model router — single API for all AI models | MCP Server (primary AI gateway) |
| **ChatGPT/OpenAI** | Via OpenRouter — GPT-4, GPT-4o-mini | Accessed through OpenRouter |
| **Codex** | Via OpenRouter — code generation | Accessed through OpenRouter |
| **NVIDIA NIM** | Local/edge inference — on sandbox containers | MCP Server (for GPU workloads) |
| **Claude Code** | Via OpenRouter — Claude 3.5 Sonnet/Haiku | Accessed through OpenRouter |
| **DigitalOcean** | Infrastructure — droplets, VPC, DNS | MCP Server (infra management) |

### Why OpenRouter as the Hub
- Single API key for OpenAI, Anthropic, Google, Meta, Mistral, etc.
- Automatic fallback between providers
- Cost tracking across all models
- No need for separate API keys per provider (unless you want direct access)

---

## Handoff from Claude

You mentioned having a "handoff" document from Claude about MVP-SSOT. Please share that document so I can incorporate those insights into the consolidated plan.

---

## Next Steps

1. **You provide**: Claude handoff document, any other notes from ChatGPT/Grok conversations
2. **You provide**: OpenRouter API key (to build the MCP server)
3. **You provide**: DigitalOcean API token (to build the DO MCP server)
4. **I build**: OpenRouter MCP server → enables me to consult other AI models
5. **I build**: DigitalOcean MCP server → enables me to manage infrastructure
6. **Together**: We consolidate the three repos into one executable plan
7. **Together**: We weed out bad ideas and fold good ones into the final architecture

---

## Questions for You Before Proceeding

1. Do you have the Claude handoff document? Can you paste it or point me to it?
2. Do you want to keep fixitfixit and sandbox as separate repos, or merge into one?
3. Is the SSOT engine still the primary product you're building, or has the vision shifted?
4. What's your current DigitalOcean state — any droplets running, any infrastructure deployed?
5. Which AI conversations (ChatGPT, Grok, etc.) have material you want to consolidate?
