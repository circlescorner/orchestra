# Dev Plane Control Panel — Build Plan

**Version**: 1.0  
**Date**: 2026-02-16  
**Architecture**: [`DEV-PLANE-ARCHITECTURE.md`](DEV-PLANE-ARCHITECTURE.md)  
**UI Spec**: [`DEV-PLANE-UI-SPEC.md`](DEV-PLANE-UI-SPEC.md)

---

## Phase 1: Dashboard + Droplet Management via DO API

**Goal**: Extend the existing FastAPI dashboard to list, create, and destroy DigitalOcean droplets.

**Dependencies**: Existing glondor.xyz droplet running, Cloudflare Access configured.

**Steps**:

1. Upgrade control plane droplet to s-2vcpu-2gb
2. Add PostgreSQL container to [`docker-compose.yml`](../cloud-init-works.txt:131) for persistent state
3. Extend [`app/server.py`](../app/server.py:1) with droplet management routes:
   - `GET /api/droplets` — list all droplets tagged with `dev-plane`
   - `POST /api/droplets` — create droplet with cloud-init
   - `DELETE /api/droplets/:id` — destroy droplet
   - `GET /api/droplets/:id/status` — poll status
4. Port the [`DropletManager`](../sources/sandbox/orchestrator/app/droplet.py:15) class into the main app
5. Add Tailwind CSS + HTMX to base template
6. Build dashboard page with droplet cards and cost summary
7. Build droplet creation form with size/region selectors
8. Add HTMX polling for droplet status updates
9. Deploy updated dashboard to glondor.xyz

**Deliverable**: Visit glondor.xyz, see all droplets, spawn/destroy from the UI.

---

## Phase 2: Install Guacamole on Control Plane

**Goal**: Apache Guacamole running on the control plane, accessible via Caddy reverse proxy.

**Dependencies**: Phase 1 complete.

**Steps**:

1. Add Guacamole containers to docker-compose.yml:
   - `guacd` — the Guacamole proxy daemon
   - `guacamole` — the web application
   - Use the existing PostgreSQL for Guacamole's connection database
2. Initialize Guacamole database schema in PostgreSQL
3. Add Caddy route: `/guacamole/*` → `guacamole:8080`
4. Configure Guacamole for header-based auth (trust Cloudflare Access headers)
5. Test: visit `glondor.xyz/guacamole/` and see the Guacamole UI
6. Test: manually add a connection to an existing box and verify RDP/VNC works
7. Update cloud-init template with Guacamole containers

**Deliverable**: Guacamole accessible at `glondor.xyz/guacamole/`, can manually connect to a test machine.

---

## Phase 3: Room Spawning

**Goal**: Click "Spawn Room" → new droplet created with desktop environment → auto-registered in Guacamole.

**Dependencies**: Phase 1 + Phase 2 complete.

**Steps**:

1. Create room cloud-init template:
   - Ubuntu 24.04 base
   - Install XFCE4 + XRDP
   - Configure XRDP to listen on port 3389
   - Set up a default user with password from secrets
   - UFW: allow only VPC traffic on port 3389
   - Signal readiness back to control plane
2. Add room management API routes:
   - `POST /api/rooms` — spawn room (creates droplet + registers in Guacamole)
   - `GET /api/rooms` — list rooms with status
   - `GET /api/rooms/:id` — room detail + Guacamole connection info
   - `DELETE /api/rooms/:id` — destroy room (remove from Guacamole + delete droplet)
3. Implement room provisioning workflow:
   - Create DO droplet with room cloud-init
   - Poll until droplet is active and has VPC IP
   - Use Guacamole REST API to create RDP connection
   - Store room metadata in PostgreSQL
4. Build Room Manager UI page per [`DEV-PLANE-UI-SPEC.md`](DEV-PLANE-UI-SPEC.md)
5. Add room status polling with HTMX
6. Test end-to-end: spawn room → wait → see it appear → Guacamole connects

**Deliverable**: Spawn a room from the UI, see it provision, Guacamole can connect to its desktop.

---

## Phase 4: Room Viewing — Embedded Desktops

**Goal**: View room desktops embedded inside the control panel page via iframes.

**Dependencies**: Phase 3 complete.

**Steps**:

1. Build Room Viewer page with three layout modes:
   - Grid view (2x2 iframe grid)
   - Tabbed view (tabs across top, single iframe below)
   - Focus view (single room, near-fullscreen)
2. Implement iframe embedding:
   - Generate Guacamole client URLs with auth tokens
   - Embed as `<iframe>` with proper sandbox attributes
   - Handle clipboard sharing permissions
3. Add Caddy wildcard subdomain routing:
   - `room*.glondor.xyz` → Guacamole client for that room
   - Alternative: keep everything under `glondor.xyz/rooms/view`
4. Implement room resize handling (Guacamole display adapts to iframe size)
5. Add keyboard shortcut to toggle between rooms
6. Add room connection status indicator (connected/disconnected/error)
7. Test with 2+ simultaneous rooms in grid view

**Deliverable**: Open glondor.xyz/rooms/view, see 2+ desktops side-by-side in the browser, interact with them.

---

## Phase 5: Multi-Cloud Support — Hetzner

**Goal**: Spawn rooms on Hetzner Cloud in addition to DigitalOcean.

**Dependencies**: Phase 4 complete.

**Steps**:

1. Abstract cloud provider interface:
   - Define `CloudProvider` base class with `create_server()`, `destroy_server()`, `list_servers()`, `get_status()`
   - Refactor [`DropletManager`](../sources/sandbox/orchestrator/app/droplet.py:15) to implement this interface for DO
   - Create `HetznerProvider` implementing the same interface
2. Add Hetzner Cloud API integration:
   - Server creation with cloud-init
   - Server lifecycle management
   - Pricing/cost data
3. Update room cloud-init for Hetzner compatibility (same Ubuntu + XFCE + XRDP)
4. Update UI:
   - Cloud provider selector in spawn dialog
   - Provider column in droplet/room lists
   - Per-provider cost breakdown
5. Configure Guacamole connections for Hetzner servers (public IP or WireGuard tunnel)
6. Handle networking: Hetzner rooms need WireGuard or public IP since no shared VPC with DO
7. Test: spawn room on Hetzner, connect via Guacamole, view in control panel

**Deliverable**: Spawn rooms on either DO or Hetzner from the same UI, view both in the room viewer.

---

## Cross-Cutting Concerns (All Phases)

### Cost Tracking
- Store hourly cost per droplet/server in DB
- Calculate running totals per cloud provider
- Display on dashboard and droplet manager
- Optional: set monthly budget alert threshold

### Error Handling
- Droplet creation failures → show error in UI, offer retry
- Guacamole connection failures → show reconnect button
- Cloud API rate limits → queue and retry with backoff

### Cloud-Init Templates
- Store templates in `/opt/sandbox/cloud-init-templates/`
- Version them alongside the codebase
- Support variable substitution for passwords, VPC IDs, etc.

### Monitoring
- Health check endpoint: `GET /api/health`
- Room connectivity check: ping Guacamole connections periodically
- Stale room detection: alert if room running >24hrs with no connections

---

## File Structure (Target)

```
app/
├── server.py              # Main FastAPI app (extended)
├── models.py              # SQLAlchemy models for rooms, droplets
├── cloud/
│   ├── __init__.py
│   ├── base.py            # CloudProvider abstract base
│   ├── digitalocean.py    # DO implementation
│   └── hetzner.py         # Hetzner implementation
├── guacamole.py           # Guacamole REST API client
├── rooms.py               # Room lifecycle management
├── templates/
│   ├── base.html          # Updated with Tailwind + HTMX
│   ├── dashboard.html     # New dashboard
│   ├── rooms.html         # Room manager
│   ├── room_viewer.html   # Embedded desktop viewer
│   ├── droplets.html      # Droplet manager
│   └── components/
│       ├── room_card.html # HTMX partial for room card
│       └── droplet_row.html
├── static/
│   ├── css/
│   └── js/
│       └── room-viewer.js # Room viewer layout switching
cloud-init-templates/
├── room-ubuntu-xfce.yml   # Room cloud-init template
└── worker-ephemeral.yml   # Ephemeral worker template
docker-compose.yml         # Updated with Guacamole + PostgreSQL
```
