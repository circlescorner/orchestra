# Dev Plane Control Panel — UI Specification

**Version**: 1.0  
**Date**: 2026-02-16  
**Companion to**: [`DEV-PLANE-ARCHITECTURE.md`](DEV-PLANE-ARCHITECTURE.md)

---

## Tech Stack Decision

**Extend the existing FastAPI dashboard** at [`app/server.py`](../app/server.py:1) rather than building from scratch.

**Rationale:**
- FastAPI + Jinja2 templates already working
- Add **HTMX** for dynamic updates without a JS framework
- Add **Alpine.js** for lightweight client-side interactivity
- Guacamole client provides its own JS — just needs an iframe container
- No need for React/Vue complexity for a control panel

**Stack:**
| Layer | Choice |
|-------|--------|
| Backend | FastAPI |
| Templates | Jinja2 |
| Dynamic Updates | HTMX |
| Client Interactivity | Alpine.js |
| CSS | Tailwind CSS via CDN |
| Desktop Embedding | Guacamole HTML5 client in iframe |

---

## Page Layout

### Navigation Structure

```
┌──────────────────────────────────────────────────────┐
│  🎛️ Dev Plane          [Rooms] [Droplets] [Settings] │
├──────────────────────────────────────────────────────┤
│                                                      │
│                   Page Content                       │
│                                                      │
└──────────────────────────────────────────────────────┘
```

### Pages

| Route | Page | Purpose |
|-------|------|---------|
| `/` | Dashboard | Overview: active rooms, droplet count, cost summary |
| `/rooms` | Room Manager | List rooms, spawn new, destroy existing |
| `/rooms/view` | Room Viewer | Embedded desktop iframes |
| `/rooms/view/:id` | Single Room | Full-screen single room iframe |
| `/droplets` | Droplet Manager | All managed droplets across clouds |
| `/droplets/new` | New Droplet | Spawn form with size/region/image options |
| `/settings` | Settings | API keys, default configs, cost limits |
| `/portainer/` | Portainer | Existing Portainer UI - proxied |
| `/terminal/` | Terminal | Existing ttyd - proxied |

---

## Dashboard Page — `/`

```
┌─────────────────────────────────────────────────────────┐
│  🎛️ Dev Plane                    [Rooms] [Droplets] [⚙] │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │  🖥️ Rooms    │  │  ☁️ Droplets │  │  💰 Cost     │    │
│  │     2/4      │  │     3       │  │  $35.20/mo   │    │
│  │   active     │  │   running   │  │  this month  │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
│                                                         │
│  Active Rooms                          [+ New Room]     │
│  ┌──────────────────┐  ┌──────────────────┐            │
│  │ room1             │  │ room2             │            │
│  │ 🟢 Connected      │  │ 🟡 Starting...    │            │
│  │ Ubuntu XFCE       │  │ Ubuntu XFCE       │            │
│  │ s-2vcpu-4gb       │  │ s-4vcpu-8gb       │            │
│  │ [View] [Destroy]  │  │ [View] [Destroy]  │            │
│  └──────────────────┘  └──────────────────┘            │
│                                                         │
│  Quick Links                                            │
│  [📦 Portainer] [🖥️ Terminal] [📄 Docs]                 │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## Room Manager Page — `/rooms`

### Room List View

```
┌─────────────────────────────────────────────────────────┐
│  Room Manager                          [+ Spawn Room]   │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌─ room1 ──────────────────────────────────────────┐  │
│  │ Status: 🟢 Running    IP: 10.132.0.5             │  │
│  │ Size: s-2vcpu-4gb     Region: nyc1               │  │
│  │ Created: 2026-02-16   Cost: $0.036/hr            │  │
│  │ [🖥️ View Desktop] [⏹️ Stop] [🗑️ Destroy]         │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─ room2 ──────────────────────────────────────────┐  │
│  │ Status: 🟡 Provisioning...                        │  │
│  │ Size: s-4vcpu-8gb     Region: nyc1               │  │
│  │ Created: 2026-02-16   Cost: $0.071/hr            │  │
│  │ [⏳ Waiting...] [🗑️ Cancel]                       │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Spawn Room Dialog

```
┌─ Spawn New Room ────────────────────────────────────┐
│                                                      │
│  Room Name:    [room3              ]                 │
│  Cloud:        [DigitalOcean ▼]                      │
│  Region:       [nyc1 ▼]                              │
│  Size:         [s-2vcpu-4gb ▼]                       │
│  Desktop:      [Ubuntu XFCE ▼]                       │
│                                                      │
│  Estimated Cost: $0.036/hr ($24/mo if always-on)     │
│                                                      │
│  [Cancel]                        [🚀 Spawn Room]     │
└──────────────────────────────────────────────────────┘
```

---

## Room Viewer Page — `/rooms/view`

This is the core feature — embedded desktops inside the control panel.

### Layout Options

**Option A: Grid View (recommended for 2-4 rooms)**

```
┌─────────────────────────────────────────────────────────┐
│  Room Viewer    [Grid] [Tabs] [Focus]    [+ New Room]   │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌─────────────────────┐  ┌─────────────────────┐      │
│  │ room1          [⛶]  │  │ room2          [⛶]  │      │
│  │┌───────────────────┐│  │┌───────────────────┐│      │
│  ││                   ││  ││                   ││      │
│  ││  Guacamole iframe ││  ││  Guacamole iframe ││      │
│  ││  - XFCE Desktop - ││  ││  - XFCE Desktop - ││      │
│  ││                   ││  ││                   ││      │
│  │└───────────────────┘│  │└───────────────────┘│      │
│  └─────────────────────┘  └─────────────────────┘      │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

**Option B: Tabbed View (recommended for 4+ rooms)**

```
┌─────────────────────────────────────────────────────────┐
│  Room Viewer    [Grid] [Tabs] [Focus]    [+ New Room]   │
├─────────────────────────────────────────────────────────┤
│  [room1] [room2] [room3] [room4]                        │
│  ┌─────────────────────────────────────────────────┐    │
│  │                                                  │    │
│  │           Guacamole iframe - room1               │    │
│  │           Full width, full height                │    │
│  │                                                  │    │
│  │                                                  │    │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

**Option C: Focus View (single room, maximum screen real estate)**

```
┌─────────────────────────────────────────────────────────┐
│  room1  [← Back] [⛶ Fullscreen]                        │
├─────────────────────────────────────────────────────────┤
│                                                         │
│                                                         │
│              Guacamole iframe - room1                   │
│              Nearly full viewport                       │
│                                                         │
│                                                         │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Recommendation

Implement all three views with a toggle. Default to **Grid** for 1-2 rooms, auto-switch to **Tabs** for 3+. **Focus** available via the expand button on any room tile.

---

## Droplet Manager Page — `/droplets`

Shows ALL managed infrastructure, not just rooms.

```
┌─────────────────────────────────────────────────────────┐
│  Droplet Manager                    [+ New Droplet]     │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  DigitalOcean                                           │
│  ┌──────────────────────────────────────────────────┐  │
│  │ Name          Status   Size         Region  Cost │  │
│  │ control-plane 🟢 Run  s-2vcpu-2gb  nyc1   $18   │  │
│  │ room1         🟢 Run  s-2vcpu-4gb  nyc1   $24   │  │
│  │ room2         🟢 Run  s-4vcpu-8gb  nyc1   $48   │  │
│  │ worker-tmp    🟡 Boot s-1vcpu-1gb  nyc1   $6    │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  Hetzner (coming soon)                                  │
│  ┌──────────────────────────────────────────────────┐  │
│  │ No servers configured. Add Hetzner API key in    │  │
│  │ Settings to enable.                               │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  Total Monthly: $96.00                                  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## User Flows

### Flow 1: Spawn a Room

```mermaid
flowchart TD
    A[User clicks + Spawn Room] --> B[Spawn dialog opens]
    B --> C[User selects size + region + desktop]
    C --> D[User clicks Spawn]
    D --> E[Dashboard calls DO API - create droplet]
    E --> F[Room card appears with Provisioning status]
    F --> G[HTMX polls /api/rooms/room3/status every 5s]
    G --> H{Droplet active?}
    H -->|No| G
    H -->|Yes| I[Dashboard registers connection in Guacamole]
    I --> J[Room card updates to Running]
    J --> K[View Desktop button becomes active]
```

### Flow 2: View a Room

```mermaid
flowchart TD
    A[User clicks View Desktop on room1] --> B[Navigate to /rooms/view?id=room1]
    B --> C[Page loads with Guacamole iframe]
    C --> D[iframe src = /guacamole/#/client/room1-connection-id]
    D --> E[Guacamole connects to room1 via RDP]
    E --> F[User sees XFCE desktop in browser]
    F --> G[User can interact - keyboard + mouse forwarded]
```

### Flow 3: Destroy a Room

```mermaid
flowchart TD
    A[User clicks Destroy on room1] --> B[Confirmation dialog]
    B --> C{Confirmed?}
    C -->|No| D[Cancel]
    C -->|Yes| E[Dashboard removes Guacamole connection]
    E --> F[Dashboard calls DO API - delete droplet]
    F --> G[Room card removed from UI]
    G --> H[Cost tracking updated]
```

---

## HTMX Integration Pattern

Use HTMX for all dynamic updates to avoid full page reloads:

```html
<!-- Room card that auto-refreshes status -->
<div hx-get="/api/rooms/room1/card"
     hx-trigger="every 5s"
     hx-swap="outerHTML">
    <!-- Room card HTML rendered server-side -->
</div>

<!-- Spawn button that posts and swaps in new card -->
<button hx-post="/api/rooms/spawn"
        hx-target="#room-list"
        hx-swap="beforeend">
    + Spawn Room
</button>

<!-- Destroy with confirmation -->
<button hx-delete="/api/rooms/room1"
        hx-confirm="Destroy room1? This cannot be undone."
        hx-target="closest .room-card"
        hx-swap="outerHTML swap:500ms">
    Destroy
</button>
```

---

## Guacamole Iframe Embedding

The Guacamole HTML5 client runs entirely in the browser. Embedding approach:

```html
<iframe
    src="/guacamole/#/client/BASE64_CONNECTION_ID"
    class="w-full h-full border-0"
    allow="clipboard-read; clipboard-write"
    sandbox="allow-scripts allow-same-origin allow-forms allow-popups">
</iframe>
```

**Key considerations:**
- Guacamole must run on the same origin or be proxied through Caddy to avoid CORS issues
- Clipboard sharing requires the `allow` attribute
- Keyboard capture works natively in Guacamole iframes
- Resize events should trigger Guacamole display resize

---

## Responsive Design

| Viewport | Behavior |
|----------|----------|
| Desktop 1920+ | Grid view shows up to 4 rooms side-by-side |
| Desktop 1280-1920 | Grid view shows 2 rooms side-by-side |
| Tablet 768-1280 | Tab view default, one room at a time |
| Mobile <768 | Focus view only, single room fullscreen |

The primary use case is desktop/tablet. Mobile is view-only (desktop interaction on phone is impractical).
