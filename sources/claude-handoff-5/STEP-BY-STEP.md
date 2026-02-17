# STEP-BY-STEP: From Zero to Working System

**Everything below is done in a browser. No admin access needed. No installs on your PC.**

---

## BEFORE YOU START — What You Need Open

- A browser (Chrome, Safari, whatever)
- Your phone with an authenticator app (Google Authenticator, Authy, etc.)
- These tabs open:
  - https://cloud.digitalocean.com (your DO account)
  - https://dash.cloudflare.com (create account if you don't have one)
  - https://www.namecheap.com (your domain registrar)

---

## STEP 1: Cloudflare Setup (10 minutes)

### 1a. Add your domain to Cloudflare

1. Go to https://dash.cloudflare.com
2. Click **"Add a Site"** (or "Add site" button, top right area)
3. Type: `circlescorner.xyz`
4. Click **"Continue"**
5. Select the **Free** plan → Click **"Continue"**
6. Cloudflare will scan your existing DNS records — let it finish
7. You'll see a list of DNS records it found. **Delete all of them.** We'll add fresh ones.
8. Add these two records:

   **Record 1:**
   - Type: `A`
   - Name: `@`
   - IPv4 address: (your DigitalOcean Reserved IP — find it at cloud.digitalocean.com → Networking → Reserved IPs)
   - Proxy status: **Proxied** (orange cloud ON)
   - TTL: Auto
   - Click Save

   **Record 2:**
   - Type: `A`
   - Name: `*`
   - IPv4 address: (same Reserved IP)
   - Proxy status: **Proxied** (orange cloud ON)
   - TTL: Auto
   - Click Save

9. Click **"Continue"**
10. Cloudflare will show you **two nameservers** like:
    ```
    anna.ns.cloudflare.com
    greg.ns.cloudflare.com
    ```
    **Write these down or leave this tab open. You need them for Step 2.**

### 1b. Configure SSL

1. In Cloudflare, click **SSL/TLS** in the left sidebar
2. Click **Overview**
3. Set encryption mode to **Full (Strict)**
4. Click **Origin Server** in the left sidebar (under SSL/TLS)
5. Click **"Create Certificate"**
6. Settings:
   - Private key type: **RSA (2048)**
   - Hostnames: leave defaults (`circlescorner.xyz` and `*.circlescorner.xyz`)
   - Certificate Validity: **15 years**
7. Click **"Create"**
8. You now see TWO text boxes:
   - **Origin Certificate** — starts with `-----BEGIN CERTIFICATE-----`
   - **Private Key** — starts with `-----BEGIN PRIVATE KEY-----`

**CRITICAL: Copy BOTH of these into a text file RIGHT NOW.**
Cloudflare will NOT show the private key again after you close this page.

Save them as:
- `origin-cert.pem` (the certificate)
- `origin-key.pem` (the private key)

Keep these safe. You'll paste them into the cloud-init in Step 4.

9. Click **"OK"** to close

---

## STEP 2: Change Nameservers at Namecheap (3 minutes)

1. Go to https://www.namecheap.com → Sign in
2. Click **"Domain List"** in the left sidebar
3. Find `circlescorner.xyz` → Click **"Manage"**
4. In the **Nameservers** section, change from whatever it says to **"Custom DNS"**
5. Enter the two Cloudflare nameservers from Step 1a:
   ```
   anna.ns.cloudflare.com
   greg.ns.cloudflare.com
   ```
   (yours might be different names — use whatever Cloudflare gave you)
6. Click the **green checkmark** to save
7. **Wait 5-30 minutes** for propagation. You can check progress at https://dnschecker.org (search for circlescorner.xyz)

### Verify it worked:

Go back to Cloudflare → your site → **Overview**. It should eventually say **"Active"** with a green checkmark. This can take up to 24 hours but usually happens in 5-30 minutes.

---

## STEP 3: Prepare DigitalOcean (5 minutes)

### 3a. Verify your Reserved IP

1. Go to https://cloud.digitalocean.com
2. Click **Networking** → **Reserved IPs**
3. Confirm you have a Reserved IP. Note the IP address.
4. If it's assigned to an old droplet, click **"Unassign"** (we'll reassign it later)

### 3b. Ensure VPC exists

1. Click **Networking** → **VPC**
2. If you don't have a VPC in **atl1 (Atlanta)**, click **"Create VPC"**:
   - Name: `sandbox-vpc`
   - Region: Atlanta (atl1)
   - IP range: leave default
   - Click Create

### 3c. Destroy any old sandbox-hub droplet

1. Click **Droplets**
2. If there's an old `sandbox-hub`, click it → **Destroy** → confirm
3. Wait for it to be fully destroyed

---

## STEP 4: Build the Cloud-Init (15 minutes of careful copy-paste)

This is the most important step. The cloud-init is a YAML script that runs on first boot and sets up everything automatically.

**Open the file `infra/cloud-init-phase1.yml` from the handoff package.**

You need to edit TWO things in it before using it:

### 4a. Paste your Origin Certificate

Find the line that says:
```
PASTE_YOUR_CLOUDFLARE_ORIGIN_CERTIFICATE_HERE
```
Replace it with the **entire contents** of your origin-cert.pem file (from Step 1b).

### 4b. Paste your Private Key

Find the line that says:
```
PASTE_YOUR_CLOUDFLARE_ORIGIN_PRIVATE_KEY_HERE
```
Replace it with the **entire contents** of your origin-key.pem file (from Step 1b).

**Make sure:**
- The certificate and key are indented correctly (each line should be indented 6 spaces from the left)
- You include the BEGIN and END lines
- There are no extra blank lines

---

## STEP 5: Create the Droplet (5 minutes)

1. Go to https://cloud.digitalocean.com → Click **"Create"** → **"Droplets"**
2. Settings:
   - **Region**: Atlanta (atl1)
   - **Image**: Ubuntu 24.04 (LTS) x64
   - **Size**: Basic → Premium Intel → $8/mo (1 GB / 1 CPU / 25 GB SSD)
   - **VPC**: Select `sandbox-vpc`
   - **Authentication**: None needed (Authelia handles auth, not SSH)
     - But if DO requires it: add any SSH key or choose password (you won't use it)
   - **Advanced Options**: Click to expand
     - Check **"Add User Data"**
     - **Paste the ENTIRE contents of your edited cloud-init-phase1.yml**
   - **Enable Backups**: Yes ($1.60/mo)
   - **Hostname**: `sandbox-hub`
3. Click **"Create Droplet"**
4. Wait for it to finish creating (1-2 minutes)

### 5b. Assign Reserved IP

1. Go to **Networking** → **Reserved IPs**
2. Click your Reserved IP
3. Assign it to `sandbox-hub`

---

## STEP 6: Wait for Boot (3-5 minutes)

The cloud-init script needs time to:
- Install packages
- Pull Docker images
- Generate secrets
- Build the dashboard container
- Start all 7+ containers

### Check boot progress:

1. Go to **Droplets** → `sandbox-hub` → Click **"Console"** (opens a web terminal)
2. Login as `root` (password auth might not be set — if you can't login, wait a few more minutes for cloud-init to finish)
3. Run:
   ```bash
   cat /opt/sandbox/status
   ```
   If it says `ready`, you're good. If the file doesn't exist yet, wait another minute.

4. Verify containers:
   ```bash
   docker ps
   ```
   You should see 7+ containers: caddy, authelia, dashboard, ttyd, box1, box2, box3, box4

---

## STEP 7: Unlock and Setup (5 minutes)

### 7a. Get setup token

In the DO Console terminal:
```bash
cat /opt/sandbox/setup-token.txt
```
**Copy this token.** You'll need it in a moment.

### 7b. Unlock ports

```bash
systemctl start setup-unlock
```
This opens ports 80/443 for 2 hours. After that, Authelia keeps them open permanently (it's protecting them).

### 7c. Open your site

In your browser, go to: **https://circlescorner.xyz**

You should see:
- The Authelia login page OR the setup wizard
- If you see a blank page, wait 60 seconds and refresh (Cloudflare might be caching)
- If you see a certificate error, check that Cloudflare SSL is set to "Full (Strict)" and the Origin Cert is correct

### 7d. Complete setup

Follow the on-screen wizard:
1. Enter the setup token
2. Create your admin username
3. Create your admin password (make it strong)
4. You'll be redirected to Authelia login
5. Log in with your new credentials
6. Authelia will ask you to set up TOTP (2FA):
   - Open your authenticator app on your phone
   - Scan the QR code
   - Enter the 6-digit code to confirm
7. You're in!

---

## STEP 8: Verify Everything Works (5 minutes)

Test each of these from your browser:

| URL | Expected Result |
|-----|----------------|
| https://circlescorner.xyz | Dashboard (after login) |
| https://circlescorner.xyz/authelia | Authelia portal |
| https://circlescorner.xyz/terminal | Web terminal (ttyd) |

### In the web terminal (https://circlescorner.xyz/terminal):

```bash
# Check all containers
docker ps

# Check disk/memory
df -h
free -m

# Verify the repo is there
ls /opt/sandbox/

# Test Claude Code is installed (optional - for future use)
claude --version
```

---

## STEP 9: Enroll Face ID — FUTURE (When Phase 1b is built)

This requires WebAuthn support in the dashboard, which hasn't been built yet.
When it's ready:
1. Open https://circlescorner.xyz on your iPhone
2. Log in normally
3. Go to Settings → Security → Enroll Face ID
4. Hold phone up → Tap confirm
5. Done. Future logins use Face ID.

---

## STEP 10: Commit the Working State

Once everything is confirmed working:

### From the web terminal:
```bash
cd /opt/sandbox/repo  # or wherever the repo lives
git add -A
git commit -m "Phase 1 complete: working infrastructure"
git push origin main
git tag phase1-v1.0
git push origin phase1-v1.0
```

### From DigitalOcean panel:
1. Go to Droplets → sandbox-hub
2. Click **"Snapshots"** → Take a snapshot
3. Name it: `sandbox-hub-phase1-working`
4. This is your restore point if anything breaks

---

## DAILY WORKFLOW (After Setup)

1. Open browser on any device (work laptop, phone, whatever)
2. Go to https://circlescorner.xyz
3. Log in (password + TOTP code)
4. Use the Dashboard for container management
5. Use /terminal for command-line work
6. Use Claude Code (via web terminal) for AI-assisted development

**OR** use https://claude.ai/code (browser-based Claude Code):
1. Point it at your GitHub repo
2. Set network access to allow your droplet IP
3. It can SSH to your server and work autonomously
4. No installs needed — it runs in Anthropic's cloud

---

## IF THINGS GO WRONG

### "I can't reach circlescorner.xyz"
1. Check Cloudflare → is the domain Active?
2. Check DO → is sandbox-hub running?
3. Check DO → is the Reserved IP assigned to sandbox-hub?
4. Use DO Console to check: `docker ps` and `docker logs sandbox-caddy-1`

### "Authelia shows a blank page"
- Check: `docker logs sandbox-authelia-1 --tail 30`
- Common cause: secrets mismatch. Try: `rm /opt/sandbox/authelia/db.sqlite3` then `docker compose restart authelia`

### "Certificate error"
- Cloudflare SSL must be set to "Full (Strict)"
- Origin cert in Caddy must match what Cloudflare generated
- Check: `docker logs sandbox-caddy-1 --tail 30`

### "Everything is broken, start over"
1. DO panel → Destroy sandbox-hub
2. Create new droplet with cloud-init (Step 5)
3. Reassign Reserved IP
4. Your DNS and Cloudflare config survive — no need to redo Steps 1-3

### "I lost my TOTP"
1. DO Console → `docker exec -it sandbox-authelia-1 /bin/sh`
2. Delete the user's TOTP: manual Authelia recovery (check Authelia docs)
3. Or nuclear: delete Authelia DB and re-run setup
