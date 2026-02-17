# THE PLAN — One Document, All Projects, All Decisions

**Generated**: 2026-02-15
**For**: Glomdor (Madison)
**Processed from**: 65-question intake + months of conversation history

---

## YOUR SITUATION (What I Now Know)

**You:** Windows work laptop (no admin), bring it home. PyCharm + Kilo Code installed and working. iPhone. Personal computer exists but unused. Work network is restrictive. Git-novice. 20+ hrs/week available.

**Your money:** Claude Pro $20 + ChatGPT Plus $20 + X Premium (Grok) ~$8 + DO ~$10 = ~$58/mo already spent. Budget ceiling: ~$150/mo. You want hard cost controls.

**Your frustration:** You keep starting over instead of finishing. You spend money on AI tools with nothing to show. The gap between vision and execution is killing you.

**Your projects (real count: 4):**
1. **Infrastructure** (fixitfixit/circlescorner.xyz) — no working deployment yet
2. **Futility's SSOT** — lots of design docs, no code yet, THE passion project
3. **neo-demo** — work project, not yours, separate concern (Square-Tooth-Monekys org)
4. **madwrapper (mw)** — quarantined, keep accessible
5. **BurgyAlarmStartV0.0** — quarantined, keep accessible (IMPORTANT)
6. ~~Intake system~~ — absorbed into Futility's
7. ~~Git sync/backup system~~ — correctly identified as wheel-reinvention, scrapped

---

## CRITICAL DECISIONS (Made Based On Your Answers)

If any feel wrong, tell me.

### 1. AUTH: Cloudflare Access (Phase 1) then Authelia (Phase 2)

You want "whatever gets me logged in fastest and is still secure." Cloudflare Access is free for 50 users, zero-trust, takes 10 minutes to set up. You log in with email (one-time code sent to somethingabstract@gmail.com) and you're in. No Docker container to debug, no Authelia config, no TOTP enrollment.

Authelia with Face ID is a Phase 2 upgrade AFTER the infrastructure is proven working. This eliminates the single biggest source of deployment failures from our previous attempts.

### 2. DASHBOARD: Portainer (now) + Custom Flask (later)

Portainer is free, industry-standard, gives you container management with a nice UI and zero code. Your custom dashboard becomes a project you build later when you have a working environment to build it in.

### 3. GIT: Standard GitHub PRs, Multi-Repo, Kilo Code Handles It

You barely use Git and struggle with all Git tools. Kilo Code in PyCharm handles commits, branches, and PRs through natural language. Standard branching (main + feature branches). No custom Git workflows. SSOT philosophy lives in process and documentation, not in custom tooling.

### 4. LLM ROUTING: OpenRouter as Brain, NVIDIA NIM as Workhorse

OpenRouter gives you one API key that routes to 200+ models with budget caps and rate limiting built in. NVIDIA NIM's 40 calls/minute free tier is your bulk workhorse for simple tasks. Claude stays the architect (complex planning only).

### 5. NO CUSTOM DEPLOYMENT SYSTEM

Docker Compose works. Cloud-init works. Don't build what exists.

### 6. REPO CLEANUP: Archive/Quarantine, Start Clean

20+ repos with names like "asdf", "sandbox2", "sandbox3" are cognitive debt. Clean it up.

---

## THE REPO MAP (New Clean Structure)

### Primary AI Dev Account: Glondor-floppydisk

This is your consolidation hub for all AI/dev projects.

| Repo | Purpose | Action |
|------|---------|--------|
| `infrastructure` | circlescorner.xyz deployment | CREATE NEW |
| `futilitys` | SSOT compiler system (the passion project) | CREATE NEW |
| `playground` | Scratch space, experiments | CREATE NEW |
| `mad_dog` | REVIEW — merge into madwrapper or quarantine |
| `neo-clone` | QUARANTINE (keep accessible) |
| `neos-moment-of-clarity` | QUARANTINE (keep accessible) |

### Work Account: Square-Tooth-Monekys

| Repo | Purpose | Action |
|------|---------|--------|
| `neo_demo` | Work onboarding (not yours, just commit access) | KEEP AS-IS |

### Legacy Account: circlescorner

Everything here gets sorted into three buckets:

**QUARANTINE (keep accessible, make private, add "QUARANTINED" README):**
| Repo | Why Quarantine |
|------|----------------|
| `BurgyAlarmStartV0.0` | IMPORTANT — you said keep accessible |
| `fixitfixit` | Has conversation history/context worth preserving |
| `MVP-FutilitySSOT` | Has design work worth referencing |
| `Phutility-s-SSOT-design-conceptualizer` | Has design concepts |
| `madwrapper` (if it exists here) | Keep accessible |

**ARCHIVE (make private, add "ARCHIVED" README, forget about):**
| Repo | Why Archive |
|------|-------------|
| `sandbox` | Superseded |
| `sandbox2` | Superseded |
| `sandbox3` | Superseded |
| `asdf` | Scratch |
| `Rapiddev` | You said archive |
| `Next-iteration-2-7-26` | Old iteration |
| `Futiliyies-scaffold` | Superseded by new futilitys |
| `altogether-now` | Old attempt |
| `freshlinux-claude` | Old attempt |

**Difference between Quarantine and Archive:**
- Quarantine = might need again, easy to find, clear README saying what it was
- Archive = done with it, just don't delete in case

---

## THE PHASES

### PHASE 0: ORGANIZE (Day 1 — Today/Tomorrow)
**Goal:** Clean slate. Agent system ready. Every project has a home.

**Steps:**
1. Set up OpenRouter account (openrouter.ai) — get API key, set $30/mo cap
2. Configure Kilo Code in PyCharm with model routing (instructions below)
3. Create new repos on Glondor-floppydisk: `infrastructure`, `futilitys`, `playground`
4. Quarantine/archive old circlescorner repos (Kilo Code does this for you)
5. Put CLAUDE.md in each new repo root
6. Verify all API keys work (Claude, OpenRouter, NVIDIA NIM)

**Human effort:** ~1 hour (account creation, API key copying)
**Agent effort:** Kilo Code handles repo creation, archiving, file setup

---

### PHASE 1: INFRASTRUCTURE (Days 2-4)
**Goal:** circlescorner.xyz loads in your browser. You can log in. You see Portainer.

**Architecture (MASSIVELY SIMPLIFIED):**
```
Browser --> Cloudflare (SSL + Access auth via email code)
              |
              v
        DO Droplet ($8/mo)
          +-- Caddy (reverse proxy, Origin Cert HTTPS)
          +-- Portainer (container management UI, port 9443)
          +-- ttyd (web terminal, behind Cloudflare Access)
          +-- box1-4 (Ubuntu sandbox containers)
```

**What we REMOVED from previous design:**
- ~~Authelia~~ replaced by Cloudflare Access
- ~~Custom Flask dashboard~~ replaced by Portainer
- ~~Setup wizard~~ not needed, Cloudflare handles auth
- ~~Hash watcher / restart watcher~~ not needed without Authelia
- ~~Password hashing at boot~~ not needed

This cuts the cloud-init from 570 lines to ~150 lines. Way fewer things to break.

**Steps:**
1. Check DO panel — destroy any existing droplets
2. Create Cloudflare account, add site, configure DNS, generate Origin Cert
3. Change Namecheap nameservers to Cloudflare
4. Set up Cloudflare Access (protect circlescorner.xyz, email-only auth)
5. Deploy minimal cloud-init (Caddy + Portainer + ttyd + boxes)
6. Assign Reserved IP
7. Test: visit circlescorner.xyz -> Cloudflare login -> email code -> Portainer loads
8. Commit and tag: `v0.1.0-infrastructure-live`

**Human effort:** ~30 min (Cloudflare clicking, DO panel, paste cloud-init)
**Agent effort:** Kilo Code generates the simplified cloud-init

---

### PHASE 1b: DEV ENVIRONMENT (Days 5-7)
**Goal:** You can develop from your browser. Web terminal accessible.

**Steps:**
1. Access ttyd (web terminal) through circlescorner.xyz/terminal
2. Install dev tools on the droplet (Node, Python, Git, etc.)
3. Clone your repos onto the droplet
4. Set up tmux for persistent sessions
5. Verify: edit code, run tests, commit — all from browser

---

### PHASE 2: FUTILITY'S SSOT MVP (Weeks 2-3)
**Goal:** A working minimal SSOT system. The core idea, proven.

**What MVP SSOT actually is:**
- A web UI where you type a change request in English
- An AI agent interprets it into a code patch
- The patch is shown to you for approval (the sacred confirm screen)
- On approval: committed to Git with full audit trail
- On rejection: logged and discarded

No confidence levels, no panel review, no bot swarm. Those are Phase 5+. The MVP proves: conversation -> interpreted patch -> human gate -> compiled truth.

**Tech:** Flask app on droplet, OpenRouter API for interpretation, Git CLI for commits, SQLite for audit log.

---

### PHASE 3: AUTH UPGRADE (Week 3-4)
Add Authelia + 2FA + Face ID as an upgrade (Cloudflare Access remains as fallback).

### PHASE 4: CUSTOM DASHBOARD (Week 4+)
Build your Flask dashboard as a project USING the working infrastructure.

### PHASE 5+: ADVANCED SSOT, SELF-HOSTED LLMs
Expand compiler, add bot services, experiment with local models on GPU cloud.

---

## KILO CODE SETUP IN PYCHARM

### API Provider Configuration

**Provider 1: OpenRouter (default for most tasks)**
```
API Base: https://openrouter.ai/api/v1
API Key: (your OpenRouter key, starts with sk-or-)
Default Model: anthropic/claude-sonnet-4
```

**Provider 2: NVIDIA NIM (bulk/simple tasks, FREE)**
```
API Base: https://integrate.api.nvidia.com/v1
API Key: (your NIM key from build.nvidia.com)
Model: nvidia/llama-3.1-nemotron-70b-instruct
Use for: formatting, simple completions, docs, boilerplate
40 requests/minute free = very useful for bulk work
```

**Provider 3: Anthropic Direct (architect mode, use sparingly)**
```
API Key: (get from console.anthropic.com when ready)
Model: claude-sonnet-4-20250514
Use ONLY for: complex multi-file architecture, critical debugging
This costs real money -- last resort only
```

### Routing Rules (Put in Kilo Code System Prompt)

```
COST MANAGEMENT RULES — FOLLOW STRICTLY:

1. DEFAULT to OpenRouter with cheapest capable model
2. Simple tasks (formatting, renaming, boilerplate): NVIDIA NIM
3. Complex tasks (architecture, debugging, multi-file): Claude via OpenRouter
4. NEVER use Claude direct API unless OpenRouter is down
5. Before ANY task, estimate token cost. If >$0.50, ask permission.
6. Log all API calls with model + estimated cost
7. Daily cap: $5. Weekly: $25. Monthly: $100.
8. At 80% of any cap: WARN. At 100%: STOP and report.
```

---

## LLM COST BREAKDOWN (Monthly Estimate)

| Service | Purpose | Cost |
|---------|---------|------|
| Claude Pro | Claude.ai chat (planning) | $20 (existing) |
| ChatGPT Plus | Backup brainstorming | $20 (existing) |
| X Premium | Grok | ~$8 (existing) |
| OpenRouter | Kilo Code primary brain (capped) | $20-30 (new) |
| NVIDIA NIM free tier | Bulk simple tasks (40 req/min) | $0 |
| DigitalOcean | Droplet + backups | $10 (existing) |
| Cloudflare | DNS + SSL + Access | $0 |
| **TOTAL** | | **$78-88/mo** |

**What you CAN cut to save money:**
- ChatGPT Plus ($20): OpenRouter accesses GPT-4o cheaper per-token
- X Premium ($8): Grok available through OpenRouter
- Cutting both = ~$50-60/mo total

**NVIDIA NIM paid tiers (you asked):**
- Free: 40 req/min, 5000/day — enough for most dev work
- Pay-as-you-go: ~$0.001-0.003 per 1K tokens depending on model
- Recommendation: Stay on free tier. Upgrade only if you consistently hit rate limits.

---

## BUDGET ENFORCEMENT

### OpenRouter (Primary Cost Control)
1. openrouter.ai -> Account -> Billing -> set $30/mo cap
2. Enable email alerts at 50%, 80%, 100%
3. Hard stop when cap hit — no surprise charges

### Kilo Code
- Cost management rules in system prompt (above)
- Estimates costs before expensive operations
- You approve or reject

### DigitalOcean
- Set billing alert at $15/mo
- No new droplets without budget review
- Clean up snapshots monthly ($0.05/GB/mo)

### Future SSOT Gated Approval
Every AI action will show:
- Estimated cost before execution
- Hourly cap: $1 | Daily: $5 | Weekly: $25 | Monthly: $100
- Any action >$0.50 requires manual approval
- Budget dashboard visible in the SSOT UI

---

## INSTALL WIZARDS (Step by Step)

### 1. OpenRouter Account
```
1. Browser: https://openrouter.ai
2. Sign up (Google or GitHub)
3. Keys -> Create Key -> name "kilo-code" -> copy it
4. Account -> Billing -> Add $10 credits
5. Set monthly limit: $30
Done. Time: 3 minutes.
```

### 2. Cloudflare Account + Domain Setup
```
1. Browser: https://dash.cloudflare.com -> Sign up (free)
2. "Add a Site" -> circlescorner.xyz -> Free plan
3. Delete any DNS records it finds
4. Add A record: Name=@ Value=(your DO Reserved IP) Proxy=ON
5. Add A record: Name=* Value=(same IP) Proxy=ON
6. Note the 2 nameservers shown
7. Browser: namecheap.com -> Domain List -> circlescorner.xyz -> Manage
8. Nameservers -> Custom DNS -> paste both Cloudflare nameservers -> save
9. Back in Cloudflare: SSL/TLS -> Full (Strict)
10. SSL/TLS -> Origin Server -> Create Certificate
    - RSA 2048, 15 years, create
    - COPY BOTH cert and key into a text file NOW (key shown only once!)
11. Zero Trust (left sidebar) -> Access -> Applications -> Add
    - Self-hosted, domain: circlescorner.xyz
    - Policy name: "email-only"
    - Action: Allow
    - Include: Emails = somethingabstract@gmail.com
    - Save
Done. Time: 15 minutes + wait for DNS propagation.
```

### 3. Kilo Code API Setup in PyCharm
```
1. Open PyCharm
2. Open Kilo Code panel
3. Settings -> API Configuration
4. Add OpenRouter:
   - Base URL: https://openrouter.ai/api/v1
   - API Key: sk-or-xxxxx (your key)
   - Model: anthropic/claude-sonnet-4
5. Add NVIDIA NIM:
   - Base URL: https://integrate.api.nvidia.com/v1
   - API Key: nvapi-xxxxx (from build.nvidia.com)
   - Model: nvidia/llama-3.1-nemotron-70b-instruct
6. Set OpenRouter as default provider
Done. Time: 5 minutes.
```

### 4. GitHub Repo Cleanup (Tell Kilo Code To Do This)
Just say to Kilo Code:
```
"Archive these repos on circlescorner: sandbox, sandbox2, sandbox3, asdf,
Rapiddev, Next-iteration-2-7-26, Futiliyies-scaffold, altogether-now,
freshlinux-claude.

Quarantine these (add QUARANTINED README but keep accessible):
BurgyAlarmStartV0.0, fixitfixit, MVP-FutilitySSOT,
Phutility-s-SSOT-design-conceptualizer.

Create these new repos on Glondor-floppydisk:
infrastructure, futilitys, playground.

Add CLAUDE.md to each new repo."
```
Kilo Code handles all the Git commands. You approve each step.

---

## WHAT HAPPENS NEXT

**Right now / tonight:**
- Phase 0: Create OpenRouter account, configure Kilo Code, clean up repos

**Tomorrow:**
- Phase 1: Deploy infrastructure (30 min of your clicking + agent builds cloud-init)

**This week:**
- Phase 1b: Dev environment working in browser

**Next week:**
- Phase 2: Futility's SSOT MVP

**No more redesigning. No more starting over. We execute.**
