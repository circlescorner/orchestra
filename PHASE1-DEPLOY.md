# Phase 1: DigitalOcean Deployment Guide

**Time required:** ~10 minutes (plus 3-5 min boot time)  
**Prerequisites:** 
- Cloudflare setup completed ([`PHASE1-CLOUDFLARE-SETUP.md`](PHASE1-CLOUDFLARE-SETUP.md))
- Origin certificate files saved to Desktop:
  - `cloudflare-origin-cert.pem`
  - `cloudflare-origin-key.pem`

**Cost:** $9.60/month ($8 droplet + $1.60 backups)

---

## Step 1: Get or Verify Reserved IP

A Reserved IP ensures your IP address doesn't change if you destroy/recreate the droplet.

### Option A: You Already Have a Reserved IP
1. Log in to **https://cloud.digitalocean.com**
2. Click **"Networking"** in left sidebar
3. Click **"Reserved IPs"** tab
4. Note your existing Reserved IP (e.g., `167.172.123.45`)
5. **Skip to Step 2**

### Option B: Create a New Reserved IP
1. Log in to **https://cloud.digitalocean.com**
2. Click **"Networking"** in left sidebar
3. Click **"Reserved IPs"** tab
4. Click **"Reserve IP Address"**
5. Choose datacenter: **New York 1** (or same as your droplet region)
6. Assign to droplet: **None** (leave unassigned for now)
7. Click **"Assign Reserved IP"**
8. Note the IP address (e.g., `167.172.123.45`)

**Important:** If you created a new Reserved IP, you need to update your Cloudflare DNS records with this IP (see Cloudflare setup guide Step 2.2).

---

## Step 2: Prepare Cloud-Init File

You need to insert your Cloudflare certificates into the cloud-init file.

### 2.1 Open the Cloud-Init File
1. Open the file **`cloud-init-phase1-simplified.yml`** in a text editor
   - File is in your `orchestra` project folder
   - Use Notepad, VSCode, or any text editor

### 2.2 Insert Origin Certificate
1. Find the line that says:
   ```
   PASTE_YOUR_CLOUDFLARE_ORIGIN_CERTIFICATE_HERE
   ```

2. Open your **`cloudflare-origin-cert.pem`** file from Desktop

3. **Copy the entire contents** (including BEGIN/END lines)

4. **Replace** the placeholder line with the certificate
   - Delete the `PASTE_YOUR...` line
   - Paste the certificate in its place
   - Make sure indentation matches (2 spaces from the left margin)

### 2.3 Insert Origin Private Key
1. Find the line that says:
   ```
   PASTE_YOUR_CLOUDFLARE_ORIGIN_PRIVATE_KEY_HERE
   ```

2. Open your **`cloudflare-origin-key.pem`** file from Desktop

3. **Copy the entire contents** (including BEGIN/END lines)

4. **Replace** the placeholder line with the private key
   - Delete the `PASTE_YOUR...` line
   - Paste the private key in its place
   - Make sure indentation matches (2 spaces from the left margin)

### 2.4 Save the File
1. Save the modified **`cloud-init-phase1-simplified.yml`**
2. Keep it open - you'll need to copy the entire contents soon

**What it should look like:**
```yaml
  - path: /opt/sandbox/certs/origin.pem
    permissions: "0600"
    content: |
      -----BEGIN CERTIFICATE-----
      MIIEpDCCBIygAwIBAgIUDqXd...
      [many lines of certificate data]
      ...aBcDeFg==
      -----END CERTIFICATE-----
```

---

## Step 3: Destroy Existing Droplet (If Any)

Only do this if you have an existing `sandbox-hub` droplet you want to replace.

### 3.1 Check for Existing Droplet
1. In DigitalOcean panel, click **"Droplets"** in left sidebar
2. Look for a droplet named **`sandbox-hub`**

### 3.2 Destroy It (If Found)
1. Click on the droplet name
2. Scroll to bottom of the page
3. Click **"Destroy"** in the Danger Zone
4. Type the droplet name to confirm: `sandbox-hub`
5. Click **"Destroy"**
6. Wait 30 seconds for deletion to complete

**Note:** Your Reserved IP will remain unaffected. That's the whole point!

---

## Step 4: Create New Droplet

### 4.1 Start Droplet Creation
1. Click **"Create"** button (top right, green button)
2. Select **"Droplets"**

### 4.2 Choose Image
1. **Distributions** tab should be selected
2. Select **Ubuntu**
3. Version: **24.04 (LTS) x64**

### 4.3 Choose Size
1. **Droplet Type**: Scroll down to **"Basic"**
2. **CPU options**: Select **"Regular"** (not Premium)
3. **Size**: Select **`$8/mo`** plan:
   - 1 GB RAM / 1 vCPU
   - 25 GB SSD
   - 1000 GB transfer

### 4.4 Choose Datacenter Region
1. Select a region close to you:
   - **New York 1** (recommended for East Coast)
   - **San Francisco 3** (recommended for West Coast)
   - **Atlanta** (if available in your account)

**Important:** Choose the same region as your Reserved IP!

### 4.5 Add Cloud-Init (User Data)
1. Scroll to **"Advanced Options"**
2. Check the box for **"Add Initialization scripts (free)"**
3. A text box will appear labeled **"Enter user data here"**
4. Go back to your **`cloud-init-phase1-simplified.yml`** file
5. **Select all** (Ctrl+A / Cmd+A)
6. **Copy** (Ctrl+C / Cmd+C)
7. **Paste** into the DigitalOcean text box

**Double-check:**
- First line should be: `#cloud-config`
- No extra spaces or lines at the beginning
- Certificate and key are properly pasted (no placeholder text remains)

### 4.6 Choose Authentication
1. Scroll to **"Authentication"**
2. Select **"SSH Key"** if you have one, OR
3. Select **"Password"** (DigitalOcean will email you a root password)

**Recommendation:** Use SSH key if you have one, password is fine for now.

### 4.7 Enable Backups
1. Scroll to **"Select additional options"**
2. **Check** the box for **"Backups"** (+$1.60/month)
   - This takes weekly snapshots automatically
   - Critical for production systems

### 4.8 Finalize Settings
1. Scroll to **"Finalize Details"**
2. **Hostname**: `sandbox-hub`
3. **Tags**: (optional) add `phase1` if you want
4. **Project**: Select your project or leave as default

### 4.9 Create the Droplet
1. Review the summary on the right:
   - $8.00/mo (droplet)
   - +$1.60/mo (backups)
   - **Total: $9.60/mo**
2. Click **"Create Droplet"** (green button at bottom)

**What happens next:** DigitalOcean will create your droplet and begin running the cloud-init script. This takes 3-5 minutes.

---

## Step 5: Assign Reserved IP

### 5.1 Wait for Droplet Creation
1. You'll see a progress bar
2. Wait until status shows **"Active"** (green dot)
3. This usually takes 30-60 seconds

### 5.2 Assign the Reserved IP
1. Click on your new **`sandbox-hub`** droplet
2. In the left sidebar, click **"Networking"**
3. Scroll to **"Reserved IP"** section
4. Click **"Add Reserved IP"**
5. Select your existing Reserved IP from the dropdown
6. Click **"Assign Reserved IP"**

**Confirmation:** You'll see the Reserved IP now listed under the droplet's IP addresses.

---

## Step 6: Monitor Cloud-Init Progress

Cloud-init is now running on your droplet. Let's monitor its progress.

### 6.1 Access Droplet Console
1. On your droplet page, click **"Access"** tab (top menu)
2. Click **"Launch Droplet Console"** button
3. A new browser window opens with a terminal

### 6.2 Log In
1. Username: **`root`**
2. Password: 
   - If you used SSH key: paste your SSH key passphrase
   - If you used password: check your email for the root password DigitalOcean sent

### 6.3 Monitor Boot Progress
Run these commands to check progress:

**Check if cloud-init is complete:**
```bash
cat /opt/sandbox/status
```
- If output is `ready`, boot is complete! ✅
- If file doesn't exist yet, wait 1-2 more minutes

**Watch cloud-init logs (optional):**
```bash
tail -f /var/log/cloud-init-output.log
```
- Press `Ctrl+C` to stop watching
- Look for `final_message` at the end when done

**Check Docker containers:**
```bash
docker ps
```
- You should see 7 containers running:
  - `caddy`
  - `portainer`
  - `ttyd`
  - `box1`, `box2`, `box3`, `box4`

**Typical boot timeline:**
- 0-1 min: Droplet comes online, cloud-init starts
- 1-2 min: Packages installing (docker, ufw, etc.)
- 2-3 min: Docker Compose downloading images
- 3-5 min: Containers starting, status file created

---

## Step 7: Verify Deployment

### 7.1 Test HTTPS Access from Browser
1. Open a **new browser tab** (or use your phone!)
2. Go to: **`https://circlescorner.xyz`**

**What should happen:**
1. Cloudflare Access intercepts the request
2. You see a login screen: **"Sign in to CirclesCorner Sandbox"**
3. Enter your email: `somethingabstract@gmail.com`
4. Click **"Send me a code"**
5. Check your email for a 6-digit PIN
6. Enter the PIN
7. You're redirected to Portainer login screen

**First-time Portainer setup:**
1. Create an admin user:
   - Username: `admin`
   - Password: (choose a strong password)
2. Click **"Create user"**
3. Select **"Get Started"** (local environment)
4. You should see the Portainer dashboard with your 7 containers!

### 7.2 Test Web Terminal Access
1. In your browser, go to: **`https://circlescorner.xyz/terminal`**
2. Cloudflare Access should recognize you (no new PIN needed)
3. You should see a **bash terminal** in your browser
4. Type: `ls /opt/sandbox` and press Enter
5. You should see: `caddy  certs  docker-compose.yml  status`

### 7.3 Test from Mobile Device
This is Madison's primary use case!

1. On your iPhone, open Safari
2. Go to: **`https://circlescorner.xyz`**
3. Log in with email PIN (same process)
4. Verify Portainer loads correctly
5. Bookmark it for quick access

---

## Step 8: Lock Down and Document

### 8.1 Take a Snapshot (Backup)
1. In DigitalOcean, go to your droplet page
2. Click **"Snapshots"** tab
3. Click **"Take Snapshot"**
4. Name it: `phase1-working-v1.0`
5. Click **"Take Snapshot"**

**Why:** If you break something later, you can restore to this known-good state.

### 8.2 Verify Firewall Rules
In the droplet console, run:
```bash
ufw status
```

**Expected output:**
```
Status: active

To                         Action      From
--                         ------      ----
22/tcp                     ALLOW       Anywhere
80/tcp                     ALLOW       Anywhere
443/tcp                    ALLOW       Anywhere
```

**This means:**
- ✅ SSH (22) open for your access
- ✅ HTTP (80) open for Cloudflare
- ✅ HTTPS (443) open for Cloudflare
- ❌ All other ports blocked

### 8.3 Test Container Status
In the console or web terminal:
```bash
docker ps --format "table {{.Names}}\t{{.Status}}"
```

**Expected:**
```
NAMES        STATUS
box4         Up X minutes
box3         Up X minutes
box2         Up X minutes
box1         Up X minutes
ttyd         Up X minutes
portainer    Up X minutes
caddy        Up X minutes
```

All should show "Up" status.

---

## Success Criteria Checklist

- [ ] Droplet created: Ubuntu 24.04, $8/mo, backups enabled
- [ ] Reserved IP assigned to droplet
- [ ] Cloud-init completed: `/opt/sandbox/status` shows "ready"
- [ ] 7 Docker containers running (caddy, portainer, ttyd, box1-4)
- [ ] Firewall active: ports 22, 80, 443 allowed
- [ ] HTTPS works: `https://circlescorner.xyz` loads
- [ ] Cloudflare Access works: email PIN authentication
- [ ] Portainer accessible: web UI loads, shows containers
- [ ] ttyd accessible: web terminal works at `/terminal`
- [ ] Mobile access works: tested from iPhone
- [ ] Snapshot created: `phase1-working-v1.0` saved

---

## What You Have Now

**Infrastructure:**
- 1 DigitalOcean droplet (Ubuntu 24.04)
- 1 Reserved IP (never changes)
- Weekly automated backups

**Services Running:**
- **Caddy**: Reverse proxy handling HTTPS (ports 80/443)
- **Portainer**: Docker management UI
- **ttyd**: Web-based terminal
- **4 Ubuntu containers**: Isolated sandboxes (box1-box4)

**Security:**
- Cloudflare Access: Email-based authentication
- Origin certificates: Encrypted traffic between Cloudflare and server
- UFW firewall: Only essential ports open
- Cloudflare DDoS protection: Automatic

**Access:**
- Web UI: `https://circlescorner.xyz/portainer`
- Web terminal: `https://circlescorner.xyz/terminal`
- Works on desktop AND mobile (iPhone)

---

## Next Steps

Your Phase 1 infrastructure is complete! 🎉

**Ready for Phase 1b: Dev Environment?**
1. Access the web terminal at `https://circlescorner.xyz/terminal`
2. Install dev tools (Node, Python, Git, tmux)
3. Clone your repos
4. Start developing from the browser

**Want to build the SSOT MVP?**
1. Proceed to **Phase 2** in [`MASTER-PLAN-FINAL.md`](MASTER-PLAN-FINAL.md)
2. Start building the Flask app for English → Code patches

---

## Troubleshooting

### Droplet created but circlescorner.xyz doesn't load?
- **Wait for DNS:** If you just set up Cloudflare, DNS can take up to 1 hour
- **Check status:** `https://www.whatsmydns.net/#A/circlescorner.xyz`
- **Verify IP:** Make sure Cloudflare A records point to your Reserved IP

### Cloud-init failed?
In the droplet console:
```bash
# Check for errors in cloud-init log
cat /var/log/cloud-init-output.log | grep -i error

# Check if docker is installed
docker --version

# Check if compose file exists
ls -la /opt/sandbox/
```

**Common issues:**
- Certificate/key not pasted correctly → redeploy with fixed cloud-init
- Docker failed to install → check `apt` logs, may need to retry
- Firewall blocked itself → use DO console to fix UFW rules

### Containers not running?
```bash
# Check container logs
docker logs caddy
docker logs portainer

# Restart all services
cd /opt/sandbox
docker compose down
docker compose up -d
```

### Portainer shows "Unable to connect"?
- Make sure you're using HTTPS: `https://circlescorner.xyz/portainer`
- Check that caddy container is running: `docker ps | grep caddy`
- Verify certificates are valid in Caddyfile

### Can't access from iPhone?
- Make sure you're on cellular/WiFi (not just WiFi with DNS issues)
- Try in private/incognito mode
- Clear Safari cache
- Verify Cloudflare Access allows your email

### Cloudflare Access PIN not arriving?
- Check spam folder
- Verify email is exactly `somethingabstract@gmail.com` in policy
- Try resending the code (wait 1 minute between attempts)
- Emails come from `no-reply@cloudflareaccess.com`

### Need to start over?
1. Destroy the droplet
2. Reserved IP remains → reuse it
3. Fix cloud-init file if needed
4. Create new droplet with corrected cloud-init
5. Assign same Reserved IP (DNS already points to it)
