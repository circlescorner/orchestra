# CLAUDE.md — Futility's Project Context

> Claude Code reads this file automatically at the start of every session.
> This is the equivalent of a brain transplant. Everything you need to know is here.

## WHAT THIS PROJECT IS

Futility's is a **machine-assisted institutional memory compiler**. It turns messy human
conversation into audited, versioned, reversible Git artifacts through formal compilation gates.

Right now we're building **Phase 1: the infrastructure** — a secure DigitalOcean droplet
at circlescorner.xyz that serves as the always-on platform for everything.

**Core principle: Truth is not spoken. Truth is compiled.**

## PRIME DIRECTIVES (These override everything)

- D0.1: SSOT is sacred — no changes without human approval
- D0.2: Conversation is not truth — chat is untrusted input
- D0.3: Truth is compiled — only deterministic code produces truth
- D0.4: Change control is mandatory — all changes go through PRs
- D0.5: Everything is reproducible
- D0.6: Rollback is first-class
- D0.7: Confirm screen is sacred — humans authorize, machines propose

## OWNER

- Handle: Glomdor (Madison)
- Email: somethingabstract@gmail.com
- Primary device: iPhone 16 + work laptop (NO admin access on laptop)
- All work must be possible from a browser. No local installs.

## CURRENT INFRASTRUCTURE

- **Domain**: circlescorner.xyz
- **Registrar**: Namecheap
- **DNS**: Should be Cloudflare (migration from DigitalOcean may be in progress)
- **Cloud**: DigitalOcean, region atl1 (Atlanta), fallback nyc1
- **Reserved IP**: Assigned (check DO panel for current value)
- **SSL**: Cloudflare Origin Certificate (Full Strict mode), 15-year validity

## ARCHITECTURE

```
User Browser → Cloudflare (SSL termination) → Caddy (Origin Cert) → Services
                                                  ├── /authelia → Authelia (2FA login)
                                                  ├── /terminal → ttyd (web terminal)
                                                  └── / → Dashboard (Flask)
```

Containers (Docker Compose):
- caddy (reverse proxy, HTTPS with Origin Cert)
- authelia (password + TOTP + future WebAuthn/Face ID)
- dashboard (Flask web UI)
- ttyd (web-based terminal — this is how Claude Code runs)
- box1, box2, box3, box4 (Ubuntu 24.04 sandbox containers)

## KNOWN ISSUES FROM PREVIOUS DEPLOYMENTS

All of these MUST be handled in any new cloud-init:

1. **No unicode/emoji in YAML** — cloud-init breaks on non-ASCII
2. **No colons in bash echo** — causes YAML parsing failures
3. **Email**: use admin@circlescorner.xyz (not example.com)
4. **Docker images**: use Docker Hub (caddy:2, authelia/authelia:latest) not GHCR
5. **Authelia secrets**: must generate jwt_secret, encryption_key, session_secret at boot
6. **Authelia HTTPS**: newer versions REQUIRE https:// in authelia_url — Cloudflare provides this
7. **Caddy /authelia routing**: must use strip_prefix so static assets load
8. **Docker network**: external network declaration must match compose network name
9. **Dashboard can't run Docker**: use host-side file-watcher services (hash-watcher, restart-watcher) for IPC
10. **Argon2 password hashing**: must use `docker run --rm authelia/authelia:latest authelia crypto hash generate argon2`
11. **Setup security**: ports 80/443 blocked by default, unlockable for 2hr via systemctl

## DEPLOYMENT PROCEDURE

Phase 1 cloud-init creates a droplet that boots with everything running. The user:
1. Creates droplet in DO panel with cloud-init pasted
2. Assigns Reserved IP
3. Waits 3-5 min
4. Uses DO Console to read setup token and unlock ports
5. Visits https://circlescorner.xyz in browser
6. Completes setup wizard (creates admin user, sets password)
7. Enrolls TOTP via authenticator app
8. Future: enrolls Face ID from iPhone

## ACCESSING THE DEV ENVIRONMENT

After Phase 1 is running, the user accesses everything through the browser:
- https://circlescorner.xyz/ → Dashboard (container management)
- https://circlescorner.xyz/terminal → Web terminal (ttyd behind Authelia)
- Claude Code is installed on the droplet and accessible through the web terminal

The user's work PC has NO admin access. Everything must work from a browser.

## WORKING WITH THIS PROJECT

- Read docs/ directory for full specifications
- Read AI-COLLABORATION-GUIDE.md for response formatting rules
- Always start by checking current state (docker ps, check logs)
- Never make changes without documenting them
- All changes should be committed to Git
- Ask before destroying or recreating resources

## FILES THAT MATTER

```
docs/00-MASTER-SPEC.md          — Complete system specification
docs/01-HANDOFF.md              — Full context for new sessions
docs/02-PLAN-OF-ACTION.md       — Step-by-step roadmap
docs/03-DOCUMENT-INVENTORY.md   — What files exist and their purpose
docs/AI-COLLABORATION-GUIDE.md  — How to interact with this project
docs/DECISIONS-LOG.md           — Architecture decision records
infra/cloud-init-phase1.yml     — Bootstrap script for the droplet
```

## BUDGET CONSTRAINTS

- DigitalOcean: ~$9.60/mo (hub + backups)
- Cloudflare: $0 (free plan)
- Claude: User has Pro subscription ($20/mo), do not suggest upgrades
- Total target: Under $50/mo all-in

## WHAT "DONE" LOOKS LIKE FOR PHASE 1

- [ ] circlescorner.xyz loads over HTTPS
- [ ] Authelia login works (password + TOTP)
- [ ] Dashboard loads behind auth
- [ ] Web terminal (ttyd) accessible behind auth
- [ ] Claude Code installed and runnable from web terminal
- [ ] 4 sandbox containers running
- [ ] Setup wizard works for first-time config
- [ ] Cloud-init is clean, tested, committed to repo
