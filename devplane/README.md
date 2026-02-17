# Dev Plane - Multi-Cloud Orchestration Dashboard

**Phase 1b**: Multi-cloud control panel with embedded desktop rooms via Guacamole.

---

## What is Dev Plane?

Dev Plane is your **one page to view everything** - a unified control panel that:

- 🌐 **Multi-Cloud Management** - Control DigitalOcean + Hetzner from one dashboard
- 🖥️ **Desktop Rooms** - Spin up on-demand XFCE desktop environments
- 📺 **Embedded Viewing** - Access desktops directly in your browser (no RDP client needed)
- 💰 **Cost Optimization** - 67% cheaper on Hetzner vs DigitalOcean
- 🔒 **Secure** - Cloudflare proxy + Caddy reverse proxy + Guacamole

---

## Quick Start

See [`DEPLOY.md`](DEPLOY.md) for step-by-step deployment instructions.

**TL;DR:**
1. Upload files to `/opt/devplane` on glondor.xyz
2. Configure `.env` with API tokens
3. Deploy via Portainer UI (single click!)
4. Access at `https://glondor.xyz/devplane`

---

## Features

### One Page Dashboard

The Dev Plane dashboard shows everything at a glance:

- **Stats Cards** - Total droplets, active rooms, cloud distribution
- **Room Manager** - 4 desktop rooms with one-click launch
- **Embedded Desktop** - View desktop directly in browser (Guacamole iframe)
- **Droplets Table** - All infrastructure across all clouds in one view

### Multi-Cloud Support

- **DigitalOcean** - Current provider (Reserved IP: 129.212.241.7)
- **Hetzner** - Coming soon (67% cost savings!)
- **More clouds** - Extensible architecture (AWS, GCP, Azure, Linode, etc.)

### Desktop Rooms

Each room is a full Ubuntu desktop environment with:
- XFCE4 desktop (lightweight, fast)
- Docker pre-installed
- Firefox browser
- Git + development tools
- VNC server (browser-accessible via Guacamole)

**Room lifecycle:**
1. Click "Launch on DO" (or Hetzner)
2. Wait ~60 seconds for creation
3. Click "View Desktop" to open embedded view
4. Use desktop directly in browser
5. Click "Delete" when done (saves costs)

---

## Architecture

```
Browser → Cloudflare → Caddy → Dev Plane App
                             ├→ Guacamole (desktop proxy)
                             ├→ DigitalOcean API
                             └→ Hetzner API

Dev Plane App → Room Droplets (DigitalOcean or Hetzner)
             └→ PostgreSQL (Guacamole connections)

Room Droplets:
  - Ubuntu 22.04 + XFCE Desktop
  - VNC Server (port 5901)
  - Docker + Git + Firefox
```

---

## File Structure

```
devplane/
├── README.md                # This file
├── DEPLOY.md                # Deployment guide
├── docker-compose.yml       # Orchestration file
├── .env.example             # Environment template
├── init/
│   └── 001-initdb.sql       # Guacamole database schema
└── app/
    ├── Dockerfile           # Dev Plane app container
    ├── requirements.txt     # Python dependencies
    ├── main.py              # FastAPI application (600 lines)
    └── templates/
        └── dashboard.html   # UI (350 lines)
```

---

## API Endpoints

Dev Plane exposes a REST API:

- `GET /` - Dashboard (HTML)
- `GET /api/droplets` - List all droplets (DO + Hetzner)
- `POST /api/rooms/create` - Create a new room
- `DELETE /api/rooms/{id}` - Delete a room
- `GET /api/guacamole/connections` - List Guacamole connections
- `GET /health` - Health check

---

## Tech Stack

**Backend:**
- FastAPI (Python web framework)
- PostgreSQL (Guacamole connection database)
- httpx (async HTTP client for cloud APIs)

**Frontend:**
- Tailwind CSS (styling)
- Alpine.js (reactive UI)
- HTMX (dynamic updates without page reload)

**Infrastructure:**
- Docker Compose (container orchestration)
- Guacamole (browser-based remote desktop gateway)
- Caddy (reverse proxy)

**Cloud APIs:**
- DigitalOcean API v2
- Hetzner Cloud API v1

---

## Cost Breakdown

### DigitalOcean
- Control plane (s-2vcpu-2gb): **$18/mo**
- Room 1-4 (s-2vcpu-2gb each): **$18/mo × 4 = $72/mo**
- **Total if all 4 rooms running**: $90/mo

### Hetzner (Cheaper!)
- Control plane (CX21): **~$6/mo**
- Room 1-4 (CX21 each): **~$6/mo × 4 = $24/mo**
- **Total if all 4 rooms running**: $30/mo

**Savings**: $60/mo (67% reduction)

### Cost Optimization Strategies
1. **On-Demand Rooms** - Only run rooms when needed, delete when idle
2. **Auto-Shutdown** - Kill rooms after 2 hours of inactivity
3. **Mix Clouds** - Control plane on DO (Reserved IP), rooms on Hetzner
4. **Spot Instances** - Use preemptible instances when available

---

## Security

- **Cloudflare Access** - Add `/devplane` and `/guacamole` to Access rules
- **API Tokens** - Stored in `.env` (never commit to Git!)
- **VNC Passwords** - Change default `devplane2026` in cloud-init
- **Database** - Guacamole PostgreSQL with strong password
- **SSL** - Full strict SSL via Cloudflare Origin Certificate

---

## Roadmap

### Phase 1b ✅ (Current)
- [x] Multi-cloud droplet management (DO + Hetzner)
- [x] Embedded desktop viewing via Guacamole
- [x] One page dashboard
- [x] Single-click deployment via Portainer

### Phase 2 (Next)
- [ ] Cost tracking dashboard
- [ ] Auto-shutdown idle rooms
- [ ] SSH terminal per room
- [ ] Custom domain per room (room1.glondor.xyz)
- [ ] Snapshot/restore room state

### Phase 3 (Future)
- [ ] Team collaboration (multi-user rooms)
- [ ] Room templates (Python dev, Node dev, etc.)
- [ ] CI/CD integration (auto-deploy to rooms)
- [ ] Metrics & monitoring (CPU, RAM, network)

---

## Troubleshooting

See [`DEPLOY.md`](DEPLOY.md#troubleshooting) for common issues and solutions.

**Quick Diagnostics:**
```bash
# Check all containers are running
docker ps

# Check Dev Plane logs
docker logs devplane_devplane_1

# Check Guacamole logs
docker logs devplane_guacamole_1

# Test DigitalOcean API
docker exec devplane_devplane_1 python -c "
import httpx, os
r = httpx.get('https://api.digitalocean.com/v2/account', 
  headers={'Authorization': f'Bearer {os.getenv(\"DIGITALOCEAN_API_TOKEN\")}'})
print(r.status_code, r.json())
"
```

---

## License

MIT

---

## Credits

Built by Madison (Glomdor) with orchestration from Kilo Code/Claude Code.

**Inspired by:**
- fixitfixit sandbox system
- MVP-FutilitySSOT philosophy
- claude-handoff-4/5 infrastructure plans

**Technologies:**
- Apache Guacamole (https://guacamole.apache.org/)
- FastAPI (https://fastapi.tiangolo.com/)
- DigitalOcean API (https://docs.digitalocean.com/reference/api/)
- Hetzner Cloud API (https://docs.hetzner.cloud/)
