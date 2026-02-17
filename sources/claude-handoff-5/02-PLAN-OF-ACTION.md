# FUTILITY'S — PLAN OF ACTION

**Date**: 2026-02-15
**Current Phase**: Phase 1 (Infrastructure)
**Current Status**: Cloud-init deployment in progress, Cloudflare migration in progress

---

## IMMEDIATE PRIORITIES (Do These First)

### Priority 0: Establish Ground Truth

Before anything else, we need to know the actual current state. Answer these questions:

- [ ] **Is there a running droplet?** Check DigitalOcean panel → Droplets. If sandbox-hub exists, note its IP.
- [ ] **Is circlescorner.xyz resolving?** Try visiting it in a browser. Note what happens (error, blank page, login screen, nothing).
- [ ] **Where is DNS currently pointed?** Check: Namecheap → is it still pointing to DO nameservers, or has it been moved to Cloudflare?
- [ ] **Is Cloudflare set up?** Check dash.cloudflare.com — is circlescorner.xyz added as a site?
- [ ] **Does a Cloudflare Origin Certificate exist?** Check Cloudflare → SSL/TLS → Origin Server.
- [ ] **What's in the fixitfixit repo on GitHub right now?** What branch? What files?

Until these are answered, any deployment plan is guessing.

---

## PHASE 1: GET THE INFRASTRUCTURE RUNNING

### Step 1: Complete Cloudflare Setup

If not already done:

1. **Add site to Cloudflare**
   - Go to dash.cloudflare.com → Add a Site → circlescorner.xyz → Free plan
   - Cloudflare will scan existing DNS records

2. **Change nameservers at Namecheap**
   - Namecheap → Domain List → circlescorner.xyz → Manage
   - Change from "DigitalOcean" to "Custom DNS"
   - Enter Cloudflare's assigned nameservers
   - Save and wait 5-30 minutes for propagation

3. **Configure DNS in Cloudflare**
   - A record: `@` → your Reserved IP → Proxied (orange cloud)
   - A record: `*` → your Reserved IP → Proxied (orange cloud)
   - TTL: Auto

4. **Generate Origin Certificate**
   - Cloudflare → SSL/TLS → Origin Server → Create Certificate
   - Hostnames: circlescorner.xyz and *.circlescorner.xyz
   - Validity: 15 years
   - RSA 2048
   - **SAVE BOTH the certificate and private key** — you can't retrieve the private key later

5. **Set SSL mode**
   - Cloudflare → SSL/TLS → Overview → Full (Strict)

### Step 2: Prepare the Cloud-Init

Create a clean cloud-init-phase1.yml that includes:

- [ ] Ubuntu 24.04 base packages (docker.io, docker-compose-v2, curl, jq, git, ufw, python3)
- [ ] Cloudflare Origin Certificate and private key embedded as write_files
- [ ] Caddy configured for HTTPS using the Origin Cert (not Let's Encrypt)
- [ ] Authelia configuration with `authelia_url: https://circlescorner.xyz/authelia`
- [ ] All Authelia secrets generated at boot (openssl rand -hex 32)
- [ ] Real Argon2 password hashing (using authelia container)
- [ ] Flask dashboard with Dockerfile embedded
- [ ] 4 sandbox containers (box1-box4, Ubuntu 24.04)
- [ ] Docker Compose file with correct network declarations
- [ ] Host-side watcher services:
  - hash-watcher: monitors /opt/sandbox/hash-request, runs password hashing on host
  - restart-watcher: monitors /opt/sandbox/restart-request, runs docker compose restart on host
- [ ] UFW firewall: deny all inbound by default
- [ ] Setup unlock service: systemctl start setup-unlock opens 80/443 for 2 hours
- [ ] Setup token generated and saved to /opt/sandbox/setup-token.txt
- [ ] Status file: /opt/sandbox/status → "ready" when boot complete
- [ ] NO unicode, NO emoji, NO problematic colons in echo statements
- [ ] All Docker images from Docker Hub (not GHCR)

### Step 3: Deploy the Droplet

1. **Destroy any existing sandbox-hub** (if one exists from previous attempts)
2. **Create new droplet**:
   - Image: Ubuntu 24.04
   - Size: s-1vcpu-1gb ($8/mo)
   - Region: atl1 (Atlanta)
   - VPC: sandbox-vpc (or create one)
   - User Data: paste the cloud-init YAML
   - SSH keys: none needed (Authelia handles auth)
   - Enable backups: Yes ($1.60/mo)
3. **Assign Reserved IP** to the new droplet
4. **Wait 3-5 minutes** for cloud-init to complete

### Step 4: First-Time Setup

1. **Access DO Console** (DigitalOcean → Droplets → sandbox-hub → Console)
2. **Check boot status**: `cat /opt/sandbox/status` (should say "ready")
3. **Check containers**: `docker ps` (should show 7 containers: caddy, authelia, dashboard, box1-4)
4. **Get setup token**: `cat /opt/sandbox/setup-token.txt`
5. **Unlock ports**: `systemctl start setup-unlock` (opens 80/443 for 2 hours)
6. **Visit https://circlescorner.xyz** in browser
7. **Complete setup wizard**: enter token, create admin user, set password, configure TOTP
8. **Verify login**: log out, log back in with credentials + TOTP code
9. **Verify dashboard**: should see container list, system status

### Step 5: Lock Down and Document

1. **Verify everything works** from iPhone (primary device)
2. **Commit the working cloud-init** to the fixitfixit repo
3. **Update DEPLOYMENT.md** with exact steps that worked
4. **Tag the repo**: `git tag phase1-v1.0`
5. **Take a droplet snapshot** in DO panel (backup of known-good state)

---

## PHASE 1b: ENHANCE THE HUB

After Phase 1 is confirmed working:

- [ ] Face ID (WebAuthn) enrollment from dashboard
- [ ] Better mobile UI (full responsive design)
- [ ] Container management from dashboard (start/stop/restart)
- [ ] Basic system monitoring (disk, CPU, memory on dashboard)
- [ ] Improve setup wizard (email change, password change)

---

## PHASE 2: WORKER SPAWNING

- [ ] DigitalOcean API integration in dashboard
- [ ] "Spawn Worker" button that creates ephemeral droplets
- [ ] Worker cloud-init template (joins Tailscale, pulls job, self-destructs)
- [ ] Worker lifecycle management (TTL sweeper, status monitoring)
- [ ] Cost tracking on dashboard

---

## PHASE 3: DATABASE

- [ ] Deploy PostgreSQL + pgvector on separate droplet
- [ ] Tailscale networking between hub and DB
- [ ] Automated backups
- [ ] Schema for captures, proposals, votes, audit logs
- [ ] Dashboard integration (job history, audit trail)

---

## PHASE 4: INTAKE SYSTEM

- [ ] Deploy the Circlescorner Intake installer on the hub
- [ ] GitHub App setup and authentication
- [ ] File upload / path block submission UI
- [ ] Ephemeral worker spawning for PR creation
- [ ] Slack notifications
- [ ] Job history and status tracking

---

## PHASE 5: BOT SERVICES (Stubs)

- [ ] Deploy containerized bot stubs (frontdesk, ingestor, evaluators)
- [ ] Service contracts defined (what each bot accepts/returns)
- [ ] Toggle system (enable/disable per bot)
- [ ] Queue/orchestrator (job scheduling, budget enforcement)
- [ ] Basic audit logging

---

## PHASE 6: COMPILER PIPELINE

- [ ] Implement Stage 1 (Interpret): LLM takes chat, produces PatchProposal
- [ ] Implement Stage 2 (Gate): Confidence scoring, risk flags
- [ ] Implement Stage 3 (Fit): Sandbox apply, lint, tests
- [ ] Implement Stage 4 (Execute): Deterministic PatchOps application
- [ ] Implement Confirm Screen: Show diff, approve/reject/revise
- [ ] Implement PR creation via gh CLI
- [ ] End-to-end test: chat → patch → PR → merge

---

## PHASE 7: GOVERNANCE & REFINEMENT

- [ ] Panel Review for high-risk changes
- [ ] Protected zones enforcement
- [ ] Budget tracking and escalation consent
- [ ] Manager PIN workflow
- [ ] Comprehensive audit trail

---

## PHASE 8: CLOUDFLARE HARDENING (If Not Already Done)

- [ ] WAF rules
- [ ] Rate limiting at Cloudflare edge
- [ ] IP allowlisting for admin paths
- [ ] DDoS protection tuning
- [ ] Page rules for caching static assets

---

## PHASE 9+: SSOT EXPANSION

- [ ] SSOT repository (approved truth content)
- [ ] Proposed truth repository (overlay/patches)
- [ ] Book repository (wiki derived from SSOT)
- [ ] Obsidian vault integration
- [ ] Knowledge graph exploration
- [ ] Cross-source verification
- [ ] Contradiction detection
- [ ] The system starts building itself

---

## DECISION FRAMEWORK FOR NEW WORK

When starting any new piece of work, apply this checklist:

1. **Does it violate a Prime Directive?** → Don't do it.
2. **Does it require a PR?** → Yes, always. All changes go through PRs.
3. **Is the confirm screen involved?** → If it changes production state, yes.
4. **Is it within the current phase?** → Don't jump phases. Phase 1 must work before Phase 2 starts.
5. **Is it documented?** → If not, document the decision first.
6. **Can it be rolled back?** → If not, redesign until it can.

---

## EMERGENCY PROCEDURES

### If circlescorner.xyz goes down:

1. Check DigitalOcean → is the droplet running?
2. If not, create a new droplet from the snapshot (or redeploy with cloud-init)
3. Reassign the Reserved IP
4. Wait for boot, verify containers

### If you lose Cloudflare access:

1. Change nameservers back to DigitalOcean at Namecheap
2. Re-add DNS records in DigitalOcean
3. Reconfigure Caddy for Let's Encrypt instead of Origin Certs

### If you lose DigitalOcean access:

1. Use recovery codes (you saved these, right?)
2. If codes don't work: contact DO support with account verification
3. Worst case: start fresh on new provider, DNS still works via Cloudflare

### If the repo gets corrupted:

1. You have git history — checkout a known-good tag
2. Cloud-init can rebuild from scratch
3. The whole point of this system is recoverability
