# Phase 1: Cloudflare Setup Guide

**Time required:** ~15 minutes  
**Prerequisites:** 
- Domain registered at Namecheap (circlescorner.xyz)
- DigitalOcean Reserved IP address (you'll need this)

---

## Step 1: Create Cloudflare Account & Add Domain

### 1.1 Sign Up for Cloudflare
1. Go to **https://dash.cloudflare.com/sign-up**
2. Use your email: `somethingabstract@gmail.com`
3. Create a password and verify your email
4. Log in to Cloudflare dashboard

### 1.2 Add Your Domain
1. Click **"Add a Site"** (orange button in top right)
2. Enter: `circlescorner.xyz`
3. Click **"Add site"**
4. Select **"Free"** plan ($0/month)
5. Click **"Continue"**

**What you'll see:** Cloudflare will scan your existing DNS records

---

## Step 2: Configure DNS Records

### 2.1 Delete All Existing Records
1. You'll see a list of DNS records Cloudflare found
2. **Delete ALL of them** (click trash icon on each row)
3. Confirm you have a blank DNS table

### 2.2 Add New A Records
You need to add **2 A records** pointing to your DigitalOcean Reserved IP.

**First record (root domain):**
1. Click **"Add record"**
2. Type: **A**
3. Name: **@**
4. IPv4 address: `[YOUR_RESERVED_IP]` (e.g., `167.172.123.45`)
5. Proxy status: **Proxied** (orange cloud icon - should be enabled by default)
6. TTL: **Auto**
7. Click **"Save"**

**Second record (wildcard subdomain):**
1. Click **"Add record"**
2. Type: **A**
3. Name: **\***
4. IPv4 address: `[YOUR_RESERVED_IP]` (same as above)
5. Proxy status: **Proxied** (orange cloud icon)
6. TTL: **Auto**
7. Click **"Save"**

### 2.3 Note the Nameservers
1. Scroll to **"Replace with Cloudflare's nameservers"** section
2. You'll see 2 nameservers like:
   - `arya.ns.cloudflare.com`
   - `seth.ns.cloudflare.com`
3. **Keep this page open** (you'll need these in Step 3)

---

## Step 3: Update Nameservers at Namecheap

### 3.1 Log in to Namecheap
1. Go to **https://namecheap.com**
2. Log in to your account
3. Click **"Domain List"** in left sidebar

### 3.2 Change Nameservers
1. Find **circlescorner.xyz** in your domain list
2. Click **"Manage"** button
3. Scroll to **"Nameservers"** section
4. Select **"Custom DNS"** from dropdown
5. Enter the 2 Cloudflare nameservers you noted earlier:
   - Nameserver 1: `arya.ns.cloudflare.com` (yours will differ)
   - Nameserver 2: `seth.ns.cloudflare.com` (yours will differ)
6. Click **"✓"** checkmark to save

**What happens next:** DNS propagation takes 5-60 minutes. Cloudflare will email you when it's complete.

### 3.3 Return to Cloudflare
1. Go back to your Cloudflare browser tab
2. Click **"Done, check nameservers"**
3. Click **"Finish"** (Cloudflare will monitor activation)

**You can proceed to Step 4 immediately while DNS propagates.**

---

## Step 4: Configure SSL Settings

### 4.1 Set SSL Mode
1. In Cloudflare dashboard, click **"SSL/TLS"** in left sidebar
2. Click **"Overview"** tab
3. Select **"Full (strict)"** encryption mode
   - **NOT** "Flexible" or "Full" - it must be "Full (strict)"
4. Wait for green checkmark confirmation

**Why:** This ensures end-to-end encryption between Cloudflare and your server.

### 4.2 Generate Origin Certificate
This is the certificate your Caddy server will use for HTTPS.

1. Still in **SSL/TLS** section, click **"Origin Server"** tab
2. Click **"Create Certificate"**
3. Settings:
   - Private key type: **RSA (2048)**
   - Hostnames: Leave default (should show `*.circlescorner.xyz` and `circlescorner.xyz`)
   - Certificate validity: **15 years**
4. Click **"Create"**

### 4.3 Save Certificate and Private Key
**CRITICAL: You can only view the private key ONCE. Do this carefully!**

1. You'll see two text boxes:
   - **Origin Certificate** (starts with `-----BEGIN CERTIFICATE-----`)
   - **Private Key** (starts with `-----BEGIN PRIVATE KEY-----`)

2. **Save the Origin Certificate:**
   - Copy the entire certificate (all lines including BEGIN/END markers)
   - Save to a text file on your Desktop: `cloudflare-origin-cert.pem`

3. **Save the Private Key:**
   - Copy the entire private key (all lines including BEGIN/END markers)
   - Save to a text file on your Desktop: `cloudflare-origin-key.pem`

4. Click **"OK"** when done

**Backup:** Also paste both into a password manager or secure note. You'll need these when deploying the droplet.

---

## Step 5: Set Up Cloudflare Access (Email Authentication)

This replaces the need for Authelia and provides simple email-based login.

### 5.1 Navigate to Zero Trust
1. In Cloudflare dashboard, click **"Zero Trust"** in left sidebar
2. If prompted, click **"Get Started"** and choose **Free** plan
3. Choose a team name (e.g., `circlescorner` or `madison-sandbox`)
4. Click **"Next"** through any onboarding prompts

### 5.2 Create Access Application
1. Click **"Access"** in left sidebar
2. Click **"Applications"**
3. Click **"Add an application"**
4. Choose **"Self-hosted"**

### 5.3 Configure Application
**Application Settings:**
1. Application name: `CirclesCorner Sandbox`
2. Session duration: `24 hours`
3. Application domain:
   - Subdomain: `[leave blank]`
   - Domain: `circlescorner.xyz`
4. Click **"Next"**

**Create Access Policy:**
1. Policy name: `Email Only - Madison`
2. Action: **Allow**
3. Under **"Configure rules"**, click **"Add include rule"**:
   - Selector: **Emails**
   - Value: `somethingabstract@gmail.com`
4. Click **"Next"**

**Additional Settings:**
1. Enable **"Accept all available identity providers"**
2. Click **"Add application"**

### 5.4 Test Email Login (Optional)
1. After creating the app, you'll see your application listed
2. The **Login methods** section should show **"One-time PIN"** is enabled by default
3. This means when you visit `circlescorner.xyz`, you'll get an email with a code

**How login works:**
1. Visit `https://circlescorner.xyz`
2. Cloudflare Access intercepts the request
3. Enter your email: `somethingabstract@gmail.com`
4. Check your email for a 6-digit code
5. Enter the code
6. You're authenticated for 24 hours

---

## Step 6: Verification Checklist

Before proceeding to deployment, verify these settings:

- [ ] DNS records: 2 A records (`@` and `*`) pointing to Reserved IP, both **Proxied**
- [ ] Nameservers updated at Namecheap (Cloudflare nameservers entered)
- [ ] SSL mode: **Full (strict)**
- [ ] Origin certificate saved to file: `cloudflare-origin-cert.pem`
- [ ] Origin private key saved to file: `cloudflare-origin-key.pem`
- [ ] Cloudflare Access application created for `circlescorner.xyz`
- [ ] Access policy allows `somethingabstract@gmail.com`

---

## What You Need for Next Step

You'll need these files when deploying the droplet:
1. **`cloudflare-origin-cert.pem`** - The origin certificate
2. **`cloudflare-origin-key.pem`** - The private key

**Next:** Proceed to [`PHASE1-DEPLOY.md`](PHASE1-DEPLOY.md) to create your DigitalOcean droplet.

---

## Troubleshooting

### DNS not propagating?
- Wait 30-60 minutes after changing nameservers
- Check status: https://www.whatsmydns.net/#A/circlescorner.xyz
- Cloudflare will email you when nameservers are detected

### Can't find Origin Server tab?
- Make sure you're in **SSL/TLS** section (left sidebar)
- Click **"Origin Server"** tab at the top
- If tab is missing, try refreshing the page

### Access application not working?
- Verify your email is **exactly** `somethingabstract@gmail.com` in the policy
- Check spam folder for the PIN code email
- Cloudflare emails come from `no-reply@cloudflareaccess.com`

### Lost the private key?
- You'll need to generate a new Origin Certificate
- Delete the old one in **SSL/TLS** > **Origin Server**
- Click **"Create Certificate"** again and save both files
