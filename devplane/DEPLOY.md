# Dev Plane Deployment Guide

## Phase 1b: Multi-Cloud Control Panel with Embedded Desktop Rooms

This guide walks through deploying the Dev Plane dashboard to your existing glondor.xyz infrastructure via Portainer.

---

## Prerequisites

✅ **Already Complete** (from Phase 1):
- glondor.xyz droplet running with Cloudflare + Caddy + Portainer
- Portainer accessible at https://glondor.xyz/portainer
- DigitalOcean API token: `dop_v1_a52db71ffd69f8fb1c6626e05f72a3705eb301a72a4ae1f371289520b75a4e48`
- Reserved IP: `129.212.241.7`

---

## Step 1: Upload Dev Plane Files to Droplet

SSH into your glondor.xyz droplet and create the Dev Plane directory:

```bash
ssh root@glondor.xyz
mkdir -p /opt/devplane
cd /opt/devplane
```

**Option A: Git Clone** (if files are in a repo)
```bash
git clone <your-repo-url> .
```

**Option B: Manual Upload** (via SCP)
```bash
# From your local machine:
scp -r devplane/* root@glondor.xyz:/opt/devplane/
```

**Option C: Create Files Manually** (if files aren't in a repo)
- Copy the contents of each file from the `devplane/` directory
- Create them on the server using `nano` or `vim`

---

## Step 2: Configure Environment Variables

Create `.env` file with your actual credentials:

```bash
cd /opt/devplane
cp .env.example .env
nano .env
```

Update with your actual values:

```env
# DigitalOcean Configuration
DIGITALOCEAN_API_TOKEN=dop_v1_a52db71ffd69f8fb1c6626e05f72a3705eb301a72a4ae1f371289520b75a4e48
DIGITALOCEAN_VPC_UUID=  # Leave blank if not using VPC
DIGITALOCEAN_REGION=nyc1

# Hetzner Configuration (leave blank for now)
HETZNER_API_TOKEN=
HETZNER_REGION=nbg1

# Guacamole Database Password (change this!)
GUACAMOLE_DB_PASSWORD=change_me_to_something_secure

# Reserved IP for room droplets
RESERVED_IP=129.212.241.7

# OpenRouter API (optional)
OPENROUTER_API_KEY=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
```

Save and exit (`Ctrl+X`, `Y`, `Enter`).

---

## Step 3: Create Caddy Network

The Docker Compose needs to connect to the existing Caddy network. Create it if it doesn't exist:

```bash
docker network create caddy_network
```

(If it says the network already exists, that's fine - proceed to next step)

---

## Step 4: Deploy via Portainer

### Method A: Portainer UI (Recommended - Single Click)

1. Go to https://glondor.xyz/portainer
2. Login (password: `glondor2026`)
3. Click **Stacks** in the left sidebar
4. Click **+ Add stack**
5. Name: `devplane`
6. Build method: **Upload**
7. Click **Upload file** and select `docker-compose.yml`
8. Scroll down to **Environment variables**
9. Click **+ add environment variable** and add each variable from your `.env` file:
   - `DIGITALOCEAN_API_TOKEN` = `dop_v1_...`
   - `GUACAMOLE_DB_PASSWORD` = `your_password`
   - `RESERVED_IP` = `129.212.241.7`
   - etc.
10. Click **Deploy the stack**

### Method B: Command Line

```bash
cd /opt/devplane
docker-compose up -d
```

---

## Step 5: Update Caddy Configuration

Add Dev Plane routes to Caddyfile:

```bash
nano /opt/Caddyfile
```

Add these lines **before** the existing `/portainer` and `/terminal` routes:

```
reverse_proxy /devplane* devplane:8000
reverse_proxy /guacamole* guacamole:8080
```

Full updated Caddyfile should look like:

```
glondor.xyz {
  tls /etc/ssl/cloudflare-origin.pem /etc/ssl/cloudflare-origin.key

  reverse_proxy /devplane* devplane:8000
  reverse_proxy /guacamole* guacamole:8080
  reverse_proxy /portainer* portainer:9000
  reverse_proxy /terminal* ttyd:7681
  
  handle /health {
    respond "OK" 200
  }

  handle {
    respond "glondor.xyz control plane" 200
  }
}
```

Reload Caddy:

```bash
docker exec caddy caddy reload --config /etc/caddy/Caddyfile
```

---

## Step 6: Verify Deployment

Check that all containers are running:

```bash
docker ps
```

You should see:
- `caddy`
- `portainer`
- `ttyd`
- `devplane_postgres`
- `devplane_guacd`
- `devplane_guacamole`
- `devplane_devplane`

---

## Step 7: Access Dev Plane

Open your browser and go to:

**https://glondor.xyz/devplane**

You should see the Dev Plane dashboard with:
- Stats cards (Total Droplets, Active Rooms, etc.)
- 4 room cards (Room 1-4)
- Droplets table

---

## Step 8: Test Room Creation

1. Click **Launch on DO** under Room 1
2. Wait ~60 seconds for the droplet to be created
3. Click **🔄 Refresh** in the top-right
4. The droplet should appear in the "All Droplets" table
5. Wait another ~60 seconds for VNC to start
6. Click **🖥️ View Desktop** to open the embedded desktop

---

## Troubleshooting

### Dev Plane not accessible

```bash
# Check Dev Plane logs
docker logs devplane_devplane_1

# Check if Caddy route is working
curl -I https://glondor.xyz/devplane
```

### Guacamole not loading

```bash
# Check Guacamole logs
docker logs devplane_guacamole_1
docker logs devplane_postgres_1

# Verify database initialized
docker exec devplane_postgres_1 psql -U guacamole_user -d guacamole_db -c "\dt"
```

### Room creation fails

```bash
# Check Dev Plane logs for API errors
docker logs -f devplane_devplane_1

# Verify DO API token
docker exec devplane_devplane_1 env | grep DIGITALOCEAN
```

### Desktop not connecting

- Wait 90-120 seconds after room creation for VNC to start
- Check the room droplet's logs in DigitalOcean console
- Verify port 5901 is open (VNC server port)

---

## Next Steps

Once Dev Plane is working on DigitalOcean:

1. **Add Hetzner** - Get Hetzner API token, add to `.env`, restart stack
2. **Custom Domains** - Point `room1.glondor.xyz` → Room 1 droplet IP
3. **Cost Tracking** - Integrate DO/Hetzner billing APIs
4. **Auto-Shutdown** - Add scheduler to kill idle rooms after 2 hours
5. **SSH Access** - Add web-based SSH terminal per room

---

## Architecture Overview

```
Browser
  ↓
Cloudflare (proxy + SSL)
  ↓
Caddy (reverse proxy)
  ├─→ /devplane → Dev Plane FastAPI app
  ├─→ /guacamole → Guacamole web UI
  ├─→ /portainer → Portainer
  └─→ /terminal → ttyd

Dev Plane FastAPI app
  ├─→ DigitalOcean API (create/list/delete droplets)
  ├─→ Hetzner API (create/list/delete servers)
  └─→ PostgreSQL (Guacamole connections DB)

Guacamole
  ├─→ guacd (Guacamole daemon - VNC/RDP/SSH proxy)
  └─→ PostgreSQL (connection config)

Room Droplets (DigitalOcean or Hetzner)
  ├─→ Ubuntu 22.04 + XFCE Desktop
  ├─→ VNC Server (port 5901)
  └─→ Docker + Git + Firefox
```

---

## File Structure

```
/opt/devplane/
├── docker-compose.yml       # Main orchestration file
├── .env                      # Environment variables (SECRETS!)
├── .env.example             # Template for .env
├── init/
│   └── 001-initdb.sql       # Guacamole database schema
└── app/
    ├── Dockerfile           # Dev Plane app container
    ├── requirements.txt     # Python dependencies
    ├── main.py              # FastAPI application
    └── templates/
        └── dashboard.html   # ONE PAGE to view everything
```

---

## Security Notes

- **Change default passwords!** (Guacamole DB, Portainer, VNC)
- **Cloudflare Access** - Configure for `/devplane` and `/guacamole`
- **API tokens** - Never commit `.env` to Git (it's in `.gitignore`)
- **Room VNC passwords** - Currently hardcoded as `devplane2026` in cloud-init
- **Database backups** - Schedule daily backups of Guacamole PostgreSQL

---

## Cost Estimate

**DigitalOcean:**
- Control plane droplet (s-2vcpu-2gb): $18/mo
- Room droplet (s-2vcpu-2gb): $18/mo each
- **Total**: $18/mo + ($18/mo × active rooms)

**Hetzner** (cheaper alternative):
- Control plane server (CX21): ~$6/mo
- Room server (CX21): ~$6/mo each
- **Total**: $6/mo + ($6/mo × active rooms)

**Savings with Hetzner**: ~67% cheaper!

---

## Support

If you encounter issues:
1. Check the Troubleshooting section above
2. Review Docker logs: `docker logs <container_name>`
3. Check Portainer UI for container status
4. Verify environment variables are set correctly

---

**Phase 1b Status**: ✅ Ready to Deploy

**Deployment Time**: ~10 minutes (Steps 1-7)

**Difficulty**: 🟢 Easy (Single user action: Deploy via Portainer UI)
