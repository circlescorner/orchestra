# FUTILITY'S — COMPLETE HANDOFF GUIDE

**Purpose**: If you're reading this, you need to understand everything about this project from scratch. This document assumes you know nothing. Read this first, then read 00-MASTER-SPEC.md for technical details.

---

## WHO BUILT THIS AND WHY

A single developer (handle: Glomdor, name: Madison) is building a personal infrastructure platform and, eventually, a truth-compilation engine. The work happens primarily through conversations with Claude (Anthropic's AI), with Madison deploying to DigitalOcean from an iPhone.

Madison's core insight: most organizations lose institutional knowledge because decisions live in chat, email, and people's heads. When people leave, the knowledge leaves. Madison is building a system where knowledge gets formally compiled — extracted from conversation, verified, gated through human approval, and stored in versioned, auditable, rollbackable form.

The first proof of concept uses Git as the truth store because Git already provides immutability, diffs, review workflows, rollbacks, provenance, and auditability for free.

---

## THE THREE THINGS BEING BUILT

### Thing 1: The Infrastructure (codename "fixitfixit")

A DigitalOcean-hosted sandbox environment at circlescorner.xyz. This is the physical platform — the servers, containers, reverse proxy, authentication, and web dashboard. Think of it as building the factory before you can build the product.

**Tech stack**: Ubuntu 24.04, Docker, Caddy (reverse proxy), Authelia (2FA authentication), Flask (dashboard), Cloudflare (SSL/DNS).

**Status**: Being deployed. Multiple cloud-init iterations. Core architecture works but deployment automation needs a clean pass.

### Thing 2: The Compiler (codename "Futility's MASTER")

The actual product. A pipeline that takes messy human input (conversation mixed with code) and compiles it into audited Git commits through formal stages: interpret, gate, fit, execute, confirm, commit.

**Key principle**: LLMs propose. Deterministic code executes. Humans approve. Nothing becomes truth without passing through all gates.

**Status**: Specified in detail (MASTER v3.5 spec exists). Not yet implemented. Waiting for infrastructure to be stable.

### Thing 3: The Intake System

A simpler proof-of-concept that automates GitHub PR creation. Upload files or paste content → system spawns an ephemeral worker droplet → worker clones repo, commits files, opens PR → worker self-destructs.

**Status**: Installer script exists and has been analyzed. Not yet deployed on production infrastructure.

---

## HOW THE PIECES FIT TOGETHER

```
Phase 1: Build the house (infrastructure)
  └── fixitfixit deploys a working server at circlescorner.xyz
  └── Authelia protects it with real 2FA
  └── Dashboard lets you manage containers from a browser

Phase 2: Move in the furniture (basic services)
  └── Worker spawning from dashboard
  └── Container management
  └── Face ID authentication

Phase 3+: Start the factory (compiler)
  └── Intake system goes live
  └── Bot services deploy as containers
  └── Queue/orchestrator manages jobs
  └── The full compilation pipeline runs

Long term: The factory builds itself
  └── You talk to the system
  └── It proposes changes to itself
  └── You approve
  └── It compiles the changes into its own codebase
  └── The system literally builds itself when you talk to it
```

---

## THE CONVERSATION HISTORY (What Has Happened)

### Early Phase (Late January / Early February 2026)

Madison developed the MASTER BASELINE SPEC (v0.2) — a comprehensive 20-section document defining the entire architecture, from Prime Directives down to deploy/rollback procedures. This established the philosophical foundation.

Madison then created the MASTER compiler spec, which evolved through patches v3.0 → v3.1 → v3.2 → v3.3 → v3.4 → v3.5, progressively adding detail about the chat-to-patch-to-Git pipeline, PatchOps JSON format, deterministic execution, confidence levels, budget system, and protected zones.

### Intake System (Early February 2026)

Madison developed the Circlescorner Intake System installer — a one-shot bash script that deploys a FastAPI control plane and ephemeral worker architecture for automated GitHub PR creation. Claude analyzed it, recommended security improvements (token rotation, payload validation, increased TTL), and helped create a Git-based patching workflow so improvements could be applied incrementally.

### Infrastructure Deployment (February 5-7, 2026)

Madison began deploying the sandbox hub on DigitalOcean. This involved extensive debugging across multiple sessions:

1. **First attempt**: Basic sandbox with FastAPI + ttyd. DNS mismatch (wrong IP), Let's Encrypt ACME challenge failures. Multiple droplet rebuilds.

2. **Second attempt**: Cloud-init based deployment with Caddy, Authelia, Flask dashboard, 4 sandbox containers. Encountered: GHCR rate limits, Authelia missing secrets, network misconfigurations, blank Authelia page (static asset routing), dashboard Docker socket permission issues.

3. **Resolution pattern**: Each issue was debugged live over SSH (Madison running commands, pasting output to Claude). Solutions were applied incrementally. After 9+ fixes, Madison correctly identified that incremental patching was creating an unreliable state.

4. **Pivot to Cloudflare**: Authelia requires HTTPS URLs in newer versions. Let's Encrypt hit rate limits. Madison decided to use Cloudflare Origin Certificates instead — free, 15-year validity, no rate limits, end-to-end encryption.

5. **DNS migration**: Started moving from DigitalOcean DNS → Cloudflare DNS. This requires changing nameservers at Namecheap (domain registrar).

6. **Current state**: Clean cloud-init created incorporating all lessons. Cloudflare migration may be in progress. No confirmed working deployment exists yet.

---

## THE REPO STRUCTURE (What Files Exist)

The "fixitfixit" repository has been through several reorganizations. The recommended clean structure:

```
fixitfixit/
├── README.md                         # Project overview + quick start
├── docs/
│   ├── SYSTEM-OVERVIEW.md            # What and why (high level)
│   ├── ARCHITECTURE.md               # Technical design details
│   ├── SECURITY-MODEL.md             # Auth, secrets, access control
│   ├── DEPLOYMENT.md                 # How to deploy (consolidated)
│   ├── OPERATIONS-RUNBOOK.md         # Day-to-day operations
│   ├── DECISIONS-LOG.md              # Architecture decision records
│   ├── AI-COLLABORATION-GUIDE.md     # How Claude should work with this project
│   ├── EVOLUTION-PLAN.md             # Phase roadmap
│   └── OPEN-QUESTIONS.md             # Tracked questions and resolutions
├── infra/
│   ├── cloud-init-phase1.yml         # Bootstrap script for hub droplet
│   └── (previous attempts may exist)
├── dashboard/
│   ├── app.py                        # Flask dashboard application
│   ├── Dockerfile                    # Dashboard container build
│   └── requirements.txt              # Python dependencies
├── scripts/                          # Helper scripts
└── terraform/                        # Future infrastructure-as-code
```

### About the AI-COLLABORATION-GUIDE.md

This is a critical document. It defines how AI assistants (Claude) should interact with this project:
- Start with current state assessment
- Acknowledge what you can't verify (no SSH access)
- Request feedback before assuming
- Follow red/green testing patterns
- Use specific response formatting
- Never make changes without documenting them

---

## THE EMOTIONAL CONTEXT (Why This Matters)

This isn't a hobby project or a coding exercise. Madison sees this as:

> "A machine-assisted institutional memory compiler. In mature form, it will ingest messy human reality, structure it, verify it, justify it, version it, preserve it, make it queryable, make it survivable. It will outlive individuals. It will prevent drift. It will make organizations remember."

The system is being built with the philosophy that the smallest fully-governed truth compiler must work first, using Git as the substrate, before expanding. Everything is deliberate. The Prime Directives aren't decorative — they're load-bearing.

Madison works primarily from an iPhone, which creates real constraints (no desktop browser features, no Claude Code CLI, small screen). The system must be operable from mobile. The "grumpy-mechanic-safe UX" principle means: if a tired mechanic with dirty hands can use it on a phone, the UX is good enough.

---

## WHAT COULD GO WRONG (Known Risks)

1. **Cloud-init fragility**: YAML is unforgiving. A single indentation error breaks the entire boot script. Previous failures were often syntax-related.

2. **Authelia complexity**: Authelia has strict configuration requirements that changed between versions. The `authelia_url` HTTPS requirement caught us off guard.

3. **Session continuity**: Each new Claude conversation loses context. The AI-COLLABORATION-GUIDE.md and this handoff exist specifically to solve this problem.

4. **Scope creep**: The full MASTER spec describes a massive system. The current goal is just Phase 1 infrastructure. Don't get pulled into building the compiler before the server works.

5. **Single-operator risk**: One person, one cloud account. If Madison loses DigitalOcean access without recovery codes, everything is gone. (Recovery codes have been saved as of Feb 7.)

---

## IF YOU'RE PICKING THIS UP (What To Do)

### If you're Claude in a new conversation:

1. Read this document first
2. Read 00-MASTER-SPEC.md for technical details
3. Read 03-PLAN-OF-ACTION.md for what to do next
4. Ask Madison what the current state is (what's deployed, what's broken)
5. Follow the AI-COLLABORATION-GUIDE.md formatting

### If you're a human contributor:

1. Read this document first
2. Read the MASTER-SPEC for architecture
3. Don't touch the Prime Directives
4. All changes go through PRs
5. The confirm screen principle applies to you too — propose, don't execute unilaterally

### If you're Madison coming back after a break:

1. Check 03-PLAN-OF-ACTION.md for where you left off
2. Check if circlescorner.xyz is up (if not, you need to redeploy)
3. Check the DECISIONS-LOG for any decisions made in recent sessions
4. Upload your latest repo zip to a new Claude conversation and reference this handoff
