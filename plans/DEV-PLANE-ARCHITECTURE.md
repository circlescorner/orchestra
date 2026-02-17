# Dev Plane Control Panel — Architecture

**Version**: 1.0  
**Date**: 2026-02-16  
**Status**: Draft  
**Builds on**: [`MASTER-PLAN-FINAL.md`](../MASTER-PLAN-FINAL.md) Phase 1 infrastructure at glondor.xyz

---

## Overview

The Dev Plane upgrades the existing glondor.xyz droplet from a simple sandbox hub into a **control plane** that orchestrates multiple cloud instances, each running an embedded desktop environment accessible as a "room" via subdomain routing.

---

## Component Diagram

```mermaid
graph TB
    subgraph Cloudflare [Cloudflare - DNS + Access]
        CF_DNS[Wildcard DNS *.glondor.xyz]
        CF_ACCESS[Zero Trust Access Policy]
    end

    subgraph ControlPlane [Control Plane Droplet - glondor.xyz]
        CADDY[Caddy Reverse Proxy]
        DASHBOARD[Dev Plane Dashboard - FastAPI]
        GUAC_SERVER[Apache Guacamole Server]
        PORTAINER[Portainer]
        DB[(PostgreSQL - state + sessions)]

        CADDY --> DASHBOARD
        CADDY --> GUAC_SERVER
        CADDY --> PORTAINER
        DASHBOARD --> DB
        DASHBOARD --> GUAC_SERVER
    end

    subgraph Room1 [Room Droplet - room1.glondor.xyz]
        XRDP1[XRDP / VNC Server]
        DESKTOP1[XFCE4 Desktop]
        DOCKER1[Docker Engine]
    end

    subgraph Room2 [Room Droplet - room2.glondor.xyz]
        XRDP2[XRDP / VNC Server]
        DESKTOP2[XFCE4 Desktop]
        DOCKER2[Docker Engine]
    end

    CF_DNS --> CADDY
    CF_ACCESS --> CADDY
    GUAC_SERVER -.RDP/VNC.-> XRDP1
    GUAC_SERVER -.RDP/VNC.-> XRDP2
    DASHBOARD -.DO API.-> Room1
    DASHBOARD -.DO API.-> Room2
```

---

## Data Flow

### 1. Room Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Dashboard as Dev Plane Dashboard
    participant DO as DigitalOcean API
    participant Guac as Guacamole
    participant Room as Room Droplet

    User->>Dashboard: Click Spawn Room
    Dashboard->>DO: Create Droplet with cloud-init
    DO-->>Dashboard: Droplet ID + IP
    Dashboard->>Dashboard: Store room metadata in DB
    Dashboard->>Dashboard: Poll droplet status
    DO-->>Dashboard: Status: active
    Dashboard->>Guac: Register connection via REST API
    Guac-->>Dashboard: Connection ID
    Dashboard-->>User: Room ready - click to connect
    User->>Dashboard: Click room tile
    Dashboard-->>User: Render iframe with Guacamole client
    User->>Guac: Interact with desktop via iframe
    Guac->>Room: RDP/VNC protocol
```

### 2. Request Routing

```
User Browser
  │
  ├─ glondor.xyz/            → Dashboard home
  ├─ glondor.xyz/rooms       → Room manager
  ├─ glondor.xyz/rooms/view  → Embedded room viewer with iframes
  ├─ glondor.xyz/droplets    → Droplet manager
  ├─ glondor.xyz/guacamole/  → Guacamole client endpoint
  ├─ glondor.xyz/portainer/  → Portainer UI
  └─ glondor.xyz/terminal/   → ttyd web terminal
```

All routes go through Cloudflare Access for authentication, then Caddy for TLS termination and reverse proxying.

---

## DNS / Routing Strategy

### Current State
- `glondor.xyz` → Cloudflare proxy → Control Plane droplet IP
- Wildcard cert from Cloudflare Origin CA covers `*.glondor.xyz`

### Target State
- `glondor.xyz` → Control Plane dashboard
- `room1.glondor.xyz`, `room2.glondor.xyz`, etc. → **NOT direct to room droplets**

### Key Decision: All Traffic Through Control Plane

Room subdomains resolve to the **control plane**, not directly to room droplets. Caddy on the control plane routes `roomN.glondor.xyz` to the Guacamole server, which then connects to the room droplet over a private network.

**Why this approach:**
- Single point of auth via Cloudflare Access
- Room droplets need no public HTTPS / certs
- Guacamole handles protocol translation centrally
- Rooms can be on a VPC with no public IP for security

### Caddy Config Pattern

```
room*.glondor.xyz {
    tls /etc/caddy/certs/origin.pem /etc/caddy/certs/origin-key.pem
    reverse_proxy guacamole:8080
}
```

### Cloudflare DNS Records
| Type | Name | Value | Proxy |
|------|------|-------|-------|
| A | `@` | Control Plane IP | ON |
| A | `*` | Control Plane IP | ON |

The wildcard A record already covers all `roomN` subdomains.

---

## Guacamole vs Kasm Workspaces — Comparison

| Criteria | Apache Guacamole | Kasm Workspaces |
|----------|-----------------|-----------------|
| **License** | Apache 2.0 - fully free | Community Edition free for 5 sessions; Enterprise paid |
| **Architecture** | Clientless gateway - connects to existing RDP/VNC | Full container platform - runs its own desktop containers |
| **Resource Usage** | Lightweight on control plane ~256MB RAM | Heavy - 4GB+ RAM minimum for server |
| **Desktop Flexibility** | Connect to ANY machine with RDP/VNC | Must use Kasm-provided Docker images |
| **Iframe Embedding** | Native support - Guacamole client is HTML5 | Supported but more complex |
| **Multi-Cloud** | Works with any cloud - just needs IP + RDP port | Tied to its own container orchestration |
| **Setup Complexity** | Moderate - needs guacd + web app + DB | Higher - full platform install |
| **Persistence** | Rooms are real VMs - full persistence | Containers are ephemeral by default |
| **Cost** | $0 software + VM costs only | $0 CE for 5 sessions, then paid |
| **Scaling** | Manual connection management | Built-in autoscaling |

### Recommendation: **Apache Guacamole**

**Reasons:**
1. **Free and unlimited** — no session caps
2. **Lightweight** — fits on the existing $8/mo control plane droplet
3. **Cloud-agnostic** — works with DO now, Hetzner later, any provider
4. **Real VMs** — rooms are persistent droplets, not ephemeral containers
5. **Simple embedding** — Guacamole client is pure HTML5/JS, trivial to iframe
6. **Existing code** — [`sources/sandbox/orchestrator/app/droplet.py`](../sources/sandbox/orchestrator/app/droplet.py:1) already has DO API integration

Kasm would be better if Madison wanted **disposable browser-only workspaces**. But the requirement is for persistent desktop rooms on separate droplets, which is exactly what Guacamole excels at.

---

## Cost Breakdown

### Control Plane (always-on)
| Component | Monthly Cost |
|-----------|-------------|
| Control Plane Droplet - s-2vcpu-2gb | $18.00 |
| Backups | $3.60 |
| Reserved IP | $5.00 |
| **Subtotal** | **$26.60** |

Note: Upgrading from s-1vcpu-1gb to s-2vcpu-2gb to accommodate Guacamole + Dashboard + Caddy + Portainer.

### Per Room (on-demand)
| Component | Monthly Cost (if always-on) | Hourly |
|-----------|---------------------------|--------|
| Room Droplet - s-2vcpu-4gb | $24.00 | $0.036 |
| Room Droplet - s-4vcpu-8gb | $48.00 | $0.071 |

### Example Scenarios
| Scenario | Monthly Cost |
|----------|-------------|
| Control plane only, no rooms | $26.60 |
| Control plane + 1 always-on room | $50.60 |
| Control plane + 2 rooms, 4hrs/day each | ~$35.00 |
| Control plane + 4 rooms, 2hrs/day each | ~$37.00 |

### Multi-Cloud (Hetzner, Phase 5)
Hetzner rooms would be ~40% cheaper for equivalent specs:
- CX21 (2vCPU/4GB): €4.85/mo vs DO $24/mo
- Significant savings for always-on rooms

---

## Security Model

1. **Cloudflare Access** — all requests authenticated before reaching control plane
2. **No public IPs on rooms** — rooms live in DO VPC, only control plane can reach them
3. **Guacamole auth** — tied to control plane session, no separate login
4. **UFW on control plane** — ports 22, 80, 443 only
5. **Room firewall** — VPC-only access, no public ports
6. **Origin cert** — Cloudflare ↔ Caddy encrypted, cert pinned to glondor.xyz

---

## Technology Stack Summary

| Layer | Technology |
|-------|-----------|
| DNS + CDN + Auth | Cloudflare Free + Access |
| Reverse Proxy | Caddy 2 |
| Dashboard | FastAPI + Jinja2 + HTMX |
| Remote Desktop Gateway | Apache Guacamole |
| Database | PostgreSQL 16 |
| Container Management | Portainer CE |
| Cloud API | DigitalOcean API v2 |
| Room OS | Ubuntu 24.04 + XFCE4 + XRDP |
| IaC | cloud-init YAML |
| Future Multi-Cloud | Hetzner Cloud API |
