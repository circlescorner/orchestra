# Orchestra

> The meta-layer that orchestrates AI tools and cloud infrastructure to build the Dev Plane factory, which builds products. First product: Futility's SSOT Engine.

## Current Status (2026-02-17)

| Phase | Name | Status |
|-------|------|--------|
| 0 | Organize | ✅ Complete |
| 1 | Infrastructure | ✅ Complete — glondor.xyz live |
| 1b | Dev Plane | ⏳ In Progress — DEPLOY.md Step 4a |
| 1c | Dev Environment | ⏳ Pending |
| 2 | SSOT Engine | 🔒 Blocked — Dev Plane must be complete first |
| 3 | Hardening | 📋 Planned |
| 4 | Expansion | 📋 Planned |

## What Is This?

**Orchestra** is a personal infrastructure project that builds and manages cloud-based development environments. It has three layers:

```
Orchestra (this repo — meta-layer, local tooling, plans)
  └── Dev Plane (cloud factory at glondor.xyz)
        └── Products (SSOT Engine is first)
```

- **Orchestra** orchestrates AI tools (OpenRouter, Claude, ChatGPT) and cloud infrastructure (DigitalOcean, Hetzner) through Kilo Code
- **Dev Plane** is the cloud-based control plane with embedded desktop rooms via Apache Guacamole, container management via Portainer, and web terminals via ttyd
- **SSOT Engine** (Futility's Single Source of Truth) is a machine-assisted institutional memory compiler for factory mechanics — turning messy human knowledge into audited, versioned, rollbackable truth

## Architecture

```
┌─────────────────────────────────────────┐
│  Gateway (glondor.xyz) — Always On      │
│  Tiny: 1 vCPU, 1GB RAM, ~$6/mo         │
│  Caddy + Cloudflare Access + Dashboard  │
│  + Portainer + ttyd                     │
└──────────────────┬──────────────────────┘
                   │ Spin up on demand
                   ▼
┌─────────────────────────────────────────┐
│  Dev Plane — On Demand                  │
│  Stronger: 2-4 vCPU, 4-8GB RAM         │
│  Guacamole + Rooms + Full Dev Env       │
│  + Portainer + ttyd                     │
└─────────────────────────────────────────┘
```

**Key decisions:**
- Domain: glondor.xyz
- Auth: Cloudflare Access (email PIN)
- Proxy: Caddy with Cloudflare Origin Certs
- Framework: FastAPI + HTMX + Tailwind CSS
- Remote Desktop: Apache Guacamole
- AI Routing: OpenRouter (200+ models)
- Cloud: DigitalOcean (primary) + Hetzner (future cost optimization)

## Repository Structure

```
orchestra/
├── README.md                  # You are here
├── MASTER-PLAN-FINAL.md       # Single source of truth — what we're building
├── BUILDERS-MANIFESTO.md      # Operating contract for builders (human + AI)
├── CHANGE-LOG.md              # Chronological changes and decisions
├── USER-MANUAL.md             # How to set up your API keys
│
├── .env.example               # Environment variable template
├── .gitignore                 # Git exclusions
├── cloud-init-works.txt       # Working DigitalOcean cloud-init
├── cloud-init-hetzner.yml     # Hetzner cloud-init (WIP)
│
├── app/                       # Gateway dashboard (local/always-on server)
└── devplane/                  # Dev Plane application (on-demand server)
    ├── app/                   # FastAPI application
    ├── docker-compose.yml     # Guacamole + PostgreSQL + Dev Plane
    ├── DEPLOY.md              # Deployment guide
    └── README.md              # Dev Plane docs
```

## Key Documents

| Document | Purpose |
|----------|---------|
| [MASTER-PLAN-FINAL.md](MASTER-PLAN-FINAL.md) | **Start here.** The single source of truth for what we're building and in what order. |
| [BUILDERS-MANIFESTO.md](BUILDERS-MANIFESTO.md) | Operating contract for any AI agent or human working on this project. Working rules, current scope, known unknowns. |
| [CHANGE-LOG.md](CHANGE-LOG.md) | Chronological record of changes and strategic decisions. Append-only. |
| [USER-MANUAL.md](USER-MANUAL.md) | How to configure API keys and secrets for the project. |
| [devplane/DEPLOY.md](devplane/DEPLOY.md) | Step-by-step Dev Plane deployment guide. Currently at Step 4a. |

> **Looking for historical docs?** The archive has been moved to a separate `orchestra-archive` directory outside this repo. It contains completed phase documents, the original alignment Q&A, orchestration framework, and all source repos.

## Quick Start for New AI Agents

1. Read [BUILDERS-MANIFESTO.md](BUILDERS-MANIFESTO.md) — understand the rules
2. Read [STATE.md](STATE.md) — check current chapter and blockers
3. Check the Current Scope section in the manifesto — understand what's in scope NOW
4. Check [CHANGE-LOG.md](CHANGE-LOG.md) — understand recent changes
5. Start working on the current chapter (read only the chapter file, not MASTER-PLAN-FINAL.md)

> **Note**: Read [MASTER-PLAN-FINAL.md](MASTER-PLAN-FINAL.md) only when the chapter explicitly lists it or when a conflict needs resolution.

## Cost Model

| Component | Monthly Cost |
|-----------|-------------|
| Gateway (always-on) | ~$6 (DO) or ~$4 (Hetzner) |
| Dev Plane (on-demand) | $0 when off, ~$27 when running (plus rooms) |
| Cloudflare | Free |
| OpenRouter | Pay-per-use (~$5-15/mo estimated) |
| **Typical month** | **~$15-30 idle, ~$40-50 with active AI** |

> **Note**: See [BUDGET.md](BUDGET.md) for authoritative budget limits, caps, and targets.
