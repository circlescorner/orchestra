# FUTILITY'S — MASTER SYSTEM SPECIFICATION

**Version**: 1.0 (Consolidated Handoff)
**Date**: 2026-02-15
**Owner**: Glomdor (Madison)
**Domain**: circlescorner.xyz
**Status**: Phase 1 infrastructure in progress

---

## PART 1: WHAT IS THIS? (The 30-Second Version)

Futility's is a **machine-assisted institutional memory compiler**. You talk to it in half-English, half-code, and it turns your words into audited, versioned, reversible artifacts through Git.

Right now it's a conversation-to-code compiler. Later it becomes a full truth-governance system for knowledge, procedures, assets, and operational memory.

The core rule that never changes: **Truth is not spoken. Truth is compiled.**

---

## PART 2: PHILOSOPHY (Why This Exists)

### The Problem

In most systems today, chat is treated as truth, decisions happen informally, knowledge drifts, history is fragmented, and authority is unclear. People say things, things get lost, nobody knows what's official.

### The Solution

This system inverts that. Conversation is provisional. Plans are provisional. Models are provisional. Only compiled, gated, versioned artifacts are authoritative.

An LLM can interpret, propose, score, and cite — but it can never execute, commit, or decide alone. Only deterministic code compiles truth. Only humans authorize it.

### The Long-Term Vision

In mature form, this system will ingest messy human reality, structure it, verify it, justify it, version it, preserve it, make it queryable, and make it survivable. It will outlive individuals, prevent drift, and make organizations remember.

Right now the truth substrate is Git. Later it expands to knowledge graphs, asset registries, operational ledgers, and validated datasets. But the compilation pipeline stays identical.

---

## PART 3: PRIME DIRECTIVES (Non-Negotiable)

These rules govern every decision in the system. They never change.

| ID | Directive | Meaning |
|----|-----------|---------|
| D0.1 | **SSOT is sacred** | The authoritative Single Source of Truth is never edited without human approval. Even auto-promotions produce an SSOT patch + audit record. |
| D0.2 | **Conversation is not truth** | All conversational outputs are untrusted unless explicitly SSOT-backed. Chat is raw sensor input. |
| D0.3 | **Truth is compiled** | Bots may propose, score, contradict, and cite — but SSOT publication is gated. Only deterministic code produces truth. |
| D0.4 | **Change control is mandatory** | Every change (code, config, pipeline rules) must go through a PR before it can affect the live system. |
| D0.5 | **Everything is reproducible** | Inputs, model versions, configs, outputs, approvals, and promotions must be logged. |
| D0.6 | **Rollback is first-class** | Known-good tags, deploy/rollback procedures, and full audit trail must exist and be testable. |
| D0.7 | **Confirm screen is sacred** | The human approval gate is where machine proposals meet human accountability. It is never bypassed. |

---

## PART 4: CURRENT IMPLEMENTATION (What Exists Today)

The system is being built in phases. There are two major workstreams:

### Workstream A: Infrastructure ("fixitfixit")

A sandbox hub deployed on DigitalOcean that provides the always-on platform where everything runs. This is the physical home for all services.

**Repository**: fixitfixit (GitHub)
**Domain**: circlescorner.xyz
**Cloud**: DigitalOcean (region: atl1, fallback: nyc1)

Components:
- **Caddy** — reverse proxy, handles routing
- **Authelia** — 2FA authentication (password + TOTP, future: Face ID/WebAuthn)
- **Flask Dashboard** — web UI for managing containers and services
- **Sandbox Containers** — 4x Ubuntu containers (box1-box4) for running workloads
- **Cloudflare** — SSL/TLS termination via Origin Certificates (Full Strict mode)

Current status: Cloud-init deployment iterating. Multiple attempts have been made. The core architecture is proven (all containers run, Authelia authenticates) but the deployment automation needs a clean pass incorporating all lessons learned.

### Workstream B: The Compiler ("Futility's MASTER")

The chat-to-patch-to-Git pipeline that is the actual product. This is the intelligence layer.

**Spec version**: MASTER v3.5
**Implementation**: Not yet deployed (infrastructure must be stable first)

This is a pipeline with defined stages:

```
User Chat → Interpret → Gate → Fit → Execute → Git PR → Human Approve → Truth
```

Detailed stage breakdown:

1. **Chat (Raw Input)** — User talks in half-English, half-code. This is untrusted intake.
2. **Interpret (Stage 1)** — LLM produces a PatchProposal (hypothesis, never fact).
3. **Gate (Stage 2)** — Confidence scoring (C0-C3), risk flags, panel review for high-risk changes.
4. **Fit (Stage 3)** — Sandbox apply, lint, tests. Does this survive contact with reality?
5. **Execute (Stage 4)** — Deterministic code applies the patch, creates the PR, writes audit log. LLMs never touch Git directly.
6. **Confirm Screen** — Human reviews diff, approves or rejects. This is the sacred gate.
7. **Git Commit** — Approved patch becomes truth. Tagged, versioned, rollbackable.

### Workstream C: The Intake System

An automated GitHub PR creation pipeline that proves the concept at small scale.

**What it does**: Accept file uploads or "path blocks" (text-format file contents), spawn ephemeral DigitalOcean worker droplets that clone a repo, commit the files, push a branch, and open a PR. Worker self-destructs after completion.

**Architecture**:
- Control Plane (always-on FastAPI app with login UI, repo dropdown, job management)
- Worker Droplets (ephemeral, 60-180s TTL, spawned per job via DigitalOcean API)
- GitHub App authentication (installation tokens, not personal tokens)
- HMAC-signed callbacks from workers to control plane
- Slack notifications on PR creation

---

## PART 5: ARCHITECTURE (Technical Design)

### 5.1 Git Repositories

| Repo | Purpose | Tags |
|------|---------|------|
| **infra.git** | Docker compose stacks, reverse proxy config, deployment/rollback scripts, dashboards, queue/orchestrator, auth configs, bot service stubs | infra-vX.Y.Z |
| **ssot.git** | Only approved truth content, Obsidian vault output, published SSOT pages | ssot-vX.Y.Z |
| **proposed.git** | Proposed truth overlays/patches (NOT authoritative), confidence reports | proposed-vX.Y.Z |
| **book.git** | Wiki/manual derived ONLY from SSOT, troubleshooting guides | book-vX.Y.Z |

Rule: No PR-free changes to any repo used by the live system.

### 5.2 Hosting Model

```
┌─────────────────────────────────────────────────────┐
│                    INTERNET                          │
│                                                      │
│  User ──HTTPS──> Cloudflare ──HTTPS──> Caddy        │
│                  (SSL termination)    (Origin Cert)  │
└────────────────────────┬────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────┐
│              BASELINE VM (always-on, $8/mo)          │
│                                                      │
│  Caddy ──> Authelia (2FA gate)                       │
│        ──> Dashboard (Flask web UI)                  │
│        ──> Bot Services (future)                     │
│                                                      │
│  Containers: box1, box2, box3, box4                  │
│  Queue/Orchestrator (future)                         │
│  Monitoring/Logging (future)                         │
└────────────────────────┬────────────────────────────┘
                         │ Tailscale (private network)
┌────────────────────────▼────────────────────────────┐
│              DB VM (future, always-on)                │
│                                                      │
│  PostgreSQL + pgvector                               │
│  Exposed only over Tailscale                         │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│              WORKER VMs (on-demand, ephemeral)        │
│                                                      │
│  Spawned by orchestrator for batch jobs              │
│  Join Tailscale, pull job bundles, compute, push     │
│  Self-destruct after completion or TTL timeout       │
└─────────────────────────────────────────────────────┘
```

### 5.3 Network Model

- **Public surface**: Only ports 80/443 via Cloudflare proxy. Everything behind Authelia 2FA.
- **Admin access**: Tailscale-only. SSH, dashboards, DB admin, internal APIs never publicly exposed.
- **DB access**: Tailscale-only. Postgres listens only on Tailscale interface.
- **Worker networking**: Tailscale. No public inbound ports on workers.
- **Secrets**: Stored on baseline VM (root-only), never committed to Git.

### 5.4 SSL/TLS Model (Current)

```
Namecheap (domain registrar)
  └── Nameservers pointed to → Cloudflare
       └── DNS: circlescorner.xyz → Reserved IP (proxied, orange cloud)
       └── SSL Mode: Full (Strict) with Origin Certificate
            └── Caddy serves HTTPS using Cloudflare Origin Cert (15-year validity)
```

### 5.5 Domain Routing

| Route | Service | Auth Required |
|-------|---------|---------------|
| / | Dashboard (web UI) | Authelia 2FA |
| /authelia | Authelia login portal | None (is the auth) |
| /api/authz/* | Authelia authorization API | None (internal) |
| /admin | Manager dashboards (future) | Tailscale-only |
| /admin/sys | Admin controls (future) | Tailscale-only |

### 5.6 Access Control Model

| Role | Authentication | Capabilities |
|------|---------------|--------------|
| **Mechanic** | Individual weekly code + TOTP/Face ID | Chat, view SSOT, submit work |
| **Manager** | PIN + elevated auth | Approve proposals, override budgets, view audit |
| **Admin** | Tailscale + full auth | System config, deploy/rollback, user management |

### 5.7 Bot Services (Future, Containerized)

Core pipeline bots:
- **Frontdesk** — Single user chat intake, produces helpfulness + capture
- **Ingestor** — Normalize captures
- **Evaluators** (2-4 parallel) — Truth evaluation
- **Contradiction Hunter** — Detect conflicts
- **Citation Maker** — Source references
- **Compiler** — Produce proposed truth + SSOT patch candidates
- **Author** — Build SSOT-only book/wiki output

Governance bots (user only talks to Coach):
- **Coach** — Only conversational governance interface
- **Philosopher** — Silent gate
- **Red Team** — Silent challenger
- **Architect** — Builder that generates PRs
- **Code Manager** — Executor: tests/deploy/rollback

Rule: A disabled bot must respond "not enabled" and log that status.

### 5.8 Database (Future)

PostgreSQL + pgvector on separate VM over Tailscale.

Stores: captures, candidate claims, votes, conflicts, citations, proposals, promotion records, audit logs, budgets, rate limits, user codes.

Archive policy: raw capture text archived after 90 days (compressed, hashed, retrievable). Derived objects persist indefinitely.

---

## PART 6: THE COMPILER PIPELINE (MASTER v3.5 Detail)

### 6.1 User Interface

Single interface: user chats with ONE website bot ("Conductor"). The Conductor:
- Accepts natural language mixed with code/paste
- Routes to appropriate pipeline stage
- Presents confirm screen before any Git operation
- Reports results

### 6.2 Patch Representation (Canonical)

Every patch is represented as two components:

**PatchOps JSON** — Machine-readable operation list:
```json
{
  "operations": [
    {
      "op": "CREATE_FILE",
      "path": "src/new_module.py",
      "content": "..."
    },
    {
      "op": "REPLACE_BLOCK",
      "path": "src/existing.py",
      "start_marker": "# --- BEGIN AUTH ---",
      "end_marker": "# --- END AUTH ---",
      "new_content": "..."
    },
    {
      "op": "DELETE_FILE",
      "path": "old_unused.py"
    }
  ]
}
```

**DiffPreview** — Human-readable unified diff showing what changes.

Operations are deterministic. REPLACE_BLOCK requires explicit markers (no fuzzy matching). LLMs never run Git or gh directly.

### 6.3 Confidence Levels

| Level | Meaning | Action |
|-------|---------|--------|
| C0 | Unverified human input | Log only |
| C1 | Machine-interpreted hypothesis | Needs evaluation |
| C2 | Evaluated, passes basic checks | Ready for confirm screen |
| C3 | Verified, tested, panel-reviewed | Ready for SSOT promotion |

### 6.4 Budget System

Truth is expensive. Verification costs money. The system tracks spend:
- Per-user throttles (mechanic code)
- System-level caps per hour/day/week
- GPU escalation budgets (hybrid: minutes + count/day)
- "WorthIt Score" — system decides when spending is justified
- Every escalation must be justified and recorded

### 6.5 Protected Zones

Certain file paths require elevated confidence (C3 minimum), doubled WorthItScore, and mandatory Panel Review:
- executor/
- auth/
- .github/workflows/
- secrets files
- Any path matching configured protected patterns

### 6.6 Size Bounds

- Max 50 files per patch (configurable)
- Max 10k lines diff (configurable)
- Automatic rejection with guidance to split if exceeded

---

## PART 7: DEPLOYMENT STATUS & KNOWN ISSUES

### What Has Been Attempted

Multiple cloud-init iterations for Phase 1 hub deployment. Issues encountered and resolved:

| Issue | Resolution | Status |
|-------|-----------|--------|
| Unicode/emoji in YAML | Stripped all non-ASCII from cloud-init | Fixed |
| Colons in echo statements | Removed problematic bash syntax | Fixed |
| Email placeholder (example.com) | Changed to admin@circlescorner.xyz | Fixed |
| Docker network label mismatch | Fixed external network declaration | Fixed |
| GHCR rate limiting | Switched to Docker Hub images | Fixed |
| Missing Authelia secrets | Generate jwt, encryption, session secrets at boot | Fixed |
| Caddy /authelia routing | Use strip_prefix for path-based proxy | Fixed |
| Authelia static assets blocked | Added bypass rule for /authelia.* resources | Fixed |
| Dashboard can't run Docker commands | Created host-side watcher services (file-based IPC) | Fixed |
| HTTP-only deployment vs Authelia HTTPS requirement | Migrated to Cloudflare SSL | Fixed |
| Let's Encrypt rate limits | Cloudflare Origin Certs (no rate limits, 15yr validity) | Fixed |

### What Needs to Happen Next

1. Complete Cloudflare DNS migration (Namecheap → Cloudflare nameservers)
2. Generate Cloudflare Origin Certificate
3. Deploy clean cloud-init with Origin Cert embedded
4. Complete setup wizard (create admin user, configure TOTP)
5. Verify all 7 containers running and accessible
6. Lock down and document the working state

### Current Blockers

- Cloudflare DNS migration may be in progress or not yet started
- Origin Certificate needs to be generated and pasted into cloud-init
- No working deployment currently exists (previous droplet likely destroyed)

---

## PART 8: WHAT "DONE" LOOKS LIKE

### Phase 1 Complete When:

- Baseline VM can be rebuilt from infra.git with one documented procedure
- circlescorner.xyz loads over HTTPS via Cloudflare
- Authelia login works (password + TOTP)
- Dashboard loads behind auth
- 4 sandbox containers (box1-4) are running
- Setup wizard works for first-time configuration
- Ports are locked by default, unlockable for 2-hour setup window
- Cloud-init is clean, tested, and committed to repo

### Phase 2+ Roadmap:

- Face ID (WebAuthn) enrollment from dashboard
- Container management from dashboard (start/stop/restart)
- Worker spawning (create on-demand droplets from dashboard)
- Tailscale integration for private networking
- PostgreSQL + pgvector on separate DB VM
- Bot services (stubs first, then real implementations)
- Queue/orchestrator for job management
- Intake system deployment
- Full compiler pipeline

---

## PART 9: COST MODEL

| Component | Monthly Cost | Notes |
|-----------|-------------|-------|
| Hub droplet (s-1vcpu-1gb, atl1) | $8.00 | Always-on |
| Backups (20% of droplet) | $1.60 | Recommended |
| Reserved IP (attached) | $0.00 | Free when attached |
| Cloudflare (free plan) | $0.00 | SSL, DNS, DDoS |
| Workers (on-demand) | Variable | ~$0.024/hr for s-2vcpu-4gb |
| **Total baseline** | **~$9.60/mo** | Hub + backups only |

---

## PART 10: KEY DECISIONS LOG (Summary)

| Decision | Choice | Why |
|----------|--------|-----|
| Cloud provider | DigitalOcean | Simple, affordable, good API |
| Region | atl1 (Atlanta) | Closest to user, with nyc1 fallback |
| Reverse proxy | Caddy | Auto-HTTPS, simple config |
| Auth | Authelia | Self-hosted 2FA, no third-party dependency |
| SSL | Cloudflare Origin Certs | No rate limits, 15yr validity, end-to-end encryption |
| DNS | Cloudflare (migrated from DO) | Required for Origin Certs and proxy |
| Container runtime | Docker + Compose | Industry standard, simple |
| Database (future) | PostgreSQL + pgvector | Proven, vector search for embeddings |
| Private networking | Tailscale | Simple WireGuard mesh |
| Setup security | Time-limited unlock (2hr) + token | Secure by default, user controls exposure window |
| VPN-only toggle | Redesigned as security modes | Normal/Restricted/Lockdown instead of VPN-required |
