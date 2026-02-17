# Handoff Package — What's In Here

**Generated**: 2026-02-15
**For**: Glomdor (Madison)
**Purpose**: Everything needed to deploy Futility's Phase 1 from a browser with zero local installs

---

## Files

| File | What It Is | Where It Goes |
|------|-----------|---------------|
| `CLAUDE.md` | Brain transplant file for Claude Code — read automatically every session | Root of your repo `/CLAUDE.md` |
| `STEP-BY-STEP.md` | Every action you need to take, in order, from a browser | `/docs/STEP-BY-STEP.md` |
| `cloud-init-phase1.yml` | The droplet bootstrap script (EDIT BEFORE USING — paste your certs) | `/infra/cloud-init-phase1.yml` |
| `00-MASTER-SPEC.md` | Complete system specification | `/docs/00-MASTER-SPEC.md` |
| `01-HANDOFF.md` | Full context for anyone picking up this project cold | `/docs/01-HANDOFF.md` |
| `02-PLAN-OF-ACTION.md` | Roadmap from current state through all phases | `/docs/02-PLAN-OF-ACTION.md` |
| `03-DOCUMENT-INVENTORY.md` | Document inventory and cleanup guide | `/docs/03-DOCUMENT-INVENTORY.md` |

## What To Do

1. Download all files
2. Put them in your Git repo at the paths shown above
3. Follow STEP-BY-STEP.md from top to bottom
4. Everything is browser-based — no admin access needed on your work PC

## Architecture

```
Work Laptop/Phone (browser only, no installs)
    |
    v
https://circlescorner.xyz (your domain)
    |
    v
Cloudflare (free plan, SSL termination, DDoS protection)
    |
    v
DigitalOcean Droplet ($8/mo, Ubuntu 24.04)
    |
    +-- Caddy (HTTPS reverse proxy with Origin Cert)
    +-- Authelia (2FA: password + TOTP, future Face ID)
    +-- Dashboard (Flask web UI for container management)
    +-- ttyd (web-based terminal — your dev environment)
    +-- box1-4 (Ubuntu sandbox containers)
```

## No-Admin-PC Solution

The "SSH MCP server" approach I mentioned earlier requires local installs.
Since you can't install anything on your work PC, the solution is different:

**Option A (primary): Web Terminal**
- ttyd runs on your droplet behind Authelia
- Access it at https://circlescorner.xyz/terminal
- Full bash terminal in your browser
- Can run Claude Code from here (install it on the droplet, not your PC)

**Option B (supplementary): claude.ai/code**
- Browser-based Claude Code at https://claude.ai/code
- Point it at your GitHub repo
- Configure network access to allow your droplet IP
- It can work on your codebase and SSH to your server
- No local installs — runs in Anthropic's cloud
- Included in your existing Pro subscription

**Option C (supplementary): DigitalOcean Console**
- Always available as a fallback
- Browser-based terminal directly to your droplet
- No auth needed beyond your DO login
- Use this for initial setup and emergency access

## Cost

| Item | Monthly |
|------|---------|
| DigitalOcean droplet | $8.00 |
| DigitalOcean backups | $1.60 |
| Cloudflare | $0.00 |
| Claude Pro (existing) | $20.00 |
| **Total** | **$29.60** |

Well under your $50 budget.
