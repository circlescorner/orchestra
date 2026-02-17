# ORCHESTRATION FRAMEWORK
## How Kilo Code Conducts the Orchestra

**Version**: 1.0  
**Date**: 2026-02-16  
**Owner**: Madison (Glomdor)  
**Status**: Operational — MCP servers active, dashboard running

---

## TL;DR

You have a working AI orchestration system **right now**. Kilo Code (this AI) uses two MCP servers as its "hands" — one reaches into OpenRouter (200+ AI models) and the other reaches into DigitalOcean (cloud infrastructure). When you say "analyze this cheaply," I call `cheap_chat`. When you say "spin up a server," I call `create_droplet`. Every action I take requires your approval click. The system is live after a VS Code restart.

```
┌──────────────────────────────────────────────────────────┐
│                    YOU - Madison                          │
│              Approve / Reject every action                │
└────────────────────────┬─────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────┐
│                KILO CODE - The Conductor                  │
│  Modes: architect / code / debug / review / orchestrator  │
│  Runs in: PyCharm via Kilo Code extension                 │
└───────┬──────────────────────────────────┬───────────────┘
        │                                  │
        ▼                                  ▼
┌───────────────────┐          ┌───────────────────────┐
│  OpenRouter MCP   │          │  DigitalOcean MCP     │
│  - chat           │          │  - list_droplets      │
│  - cheap_chat     │          │  - create_droplet     │
│  - list_models    │          │  - delete_droplet     │
│  - get_credits    │          │  - get_account        │
│                   │          │  - list_apps          │
│  Routes to:       │          │  - list_databases     │
│  Claude, GPT,     │          │                       │
│  NIM, Gemini...   │          │  Manages:             │
│  200+ models      │          │  circlescorner.xyz    │
└───────────────────┘          └───────────────────────┘
```

---

## Section 1: How Orchestration Actually Works

### The Mechanism

Kilo Code orchestrates through **MCP (Model Context Protocol) servers**. These are small Node.js processes that run locally on your machine and expose tools that I can call. Think of them as USB adapters — they plug external services into my tool belt.

**This is not theoretical.** The servers are installed, configured, and ready:

| Component | Location | Status |
|-----------|----------|--------|
| OpenRouter MCP | `C:\Users\MM00051940\AppData\Roaming\Kilo-Code\MCP\openrouter-server\` | ✅ Active |
| DigitalOcean MCP | `C:\Users\MM00051940\AppData\Roaming\Kilo-Code\MCP\digitalocean-server\` | ✅ Active |
| MCP Settings | `C:\Users\MM00051940\.kilocode\globalStorage\kilo code.kilo-code\settings\mcp_settings.json` | ✅ Configured |
| Dashboard | [`app/server.py`](app/server.py:1) at http://127.0.0.1:8080 | ✅ Running |

### The Flow

1. **You say something** — "Deploy a droplet for the sandbox"
2. **I interpret** — I determine which MCP tool to call and with what parameters
3. **I propose** — Kilo Code shows you exactly what tool call I want to make
4. **You approve** — You click "Allow" (or reject it)
5. **MCP executes** — The server makes the API call to DigitalOcean/OpenRouter
6. **I get results** — The response comes back to me as structured JSON
7. **I continue** — I use the results to take the next step or report back

### Why This Matters

Without MCP servers, I can only read/write files and run terminal commands. With them, I can:
- **Query 200+ AI models** without you leaving your IDE
- **Create/destroy cloud infrastructure** programmatically
- **Check costs** across both AI usage and cloud spend
- **Chain operations** — create a droplet, then ask a cheap model to generate its config

---

## Section 2: Service Integration Map

### Service 1: Kilo Code

| Property | Value |
|----------|-------|
| **Connection** | Native — this IS Kilo Code |
| **Tools** | File read/write, terminal commands, mode switching, MCP tool calls |
| **When to use** | Always — it's the orchestrator for everything |
| **Cost** | Included in your Kilo Code subscription |
| **Limitations** | Requires your approval for every tool call; context window depends on model |

**Modes available:**
- **Architect** — Planning, design, markdown docs
- **Code** — Write/edit source code
- **Debug** — Troubleshoot issues, add logging
- **Review** — Code review, diff analysis
- **Orchestrator** — Multi-step coordination across modes

### Service 2: OpenRouter

| Property | Value |
|----------|-------|
| **Connection** | MCP Server at [`openrouter-server/index.js`](../../AppData/Roaming/Kilo-Code/MCP/openrouter-server/index.js:1) |
| **API Key** | Stored in MCP settings (env: `OPENROUTER_API_KEY`) |
| **When to use** | Any time you need a different AI model's perspective or cheap bulk processing |
| **Cost** | Pay-per-token, varies by model (see routing table below) |
| **Limitations** | Rate limits vary by model; credit balance applies |

**Tools:**

| Tool | Parameters | Purpose |
|------|-----------|---------|
| `chat` | `model`, `messages`, `temperature?`, `max_tokens?` | Send completion to any specific model |
| `cheap_chat` | `messages`, `task_complexity?` | Auto-route to cheapest model for the task |
| `list_models` | `limit?` | Browse available models and pricing |
| `get_credits` | none | Check remaining credit balance |

**Model routing in `cheap_chat`:**

| Complexity | Model | Approx Cost/Request |
|------------|-------|-------------------|
| `simple` | `anthropic/claude-3.5-haiku` | ~$0.001 |
| `standard` | `openai/gpt-4o-mini` | ~$0.003 |
| `complex` | `anthropic/claude-3.5-sonnet` | ~$0.02 |

### Service 3: ChatGPT / Codex

| Property | Value |
|----------|-------|
| **Connection** | Via OpenRouter MCP — use `chat` tool with OpenAI model IDs |
| **Model IDs** | `openai/gpt-4o`, `openai/gpt-4o-mini`, `openai/gpt-4-turbo`, `openai/o1-preview` |
| **When to use** | Code generation, general reasoning, tasks where GPT excels |
| **Cost** | Billed through OpenRouter credits |
| **Limitations** | Context windows vary (128K for GPT-4o); no direct API key needed |

**Example call:**
```
chat(model: "openai/gpt-4o-mini", messages: [{role: "user", content: "..."}])
```

### Service 4: NVIDIA NIM

| Property | Value |
|----------|-------|
| **Connection** | Via OpenRouter MCP — use `chat` tool with NVIDIA model IDs |
| **Model IDs** | `nvidia/llama-3.1-nemotron-70b-instruct` and others |
| **When to use** | Bulk simple tasks — formatting, classification, summarization |
| **Cost** | Free tier: 40 requests/minute via build.nvidia.com |
| **Limitations** | 40 req/min rate limit; quality varies; best for simple tasks |

**Direct API alternative** (needs setup):
- Get free API key from https://build.nvidia.com
- Could add as separate MCP server for direct access
- Currently accessible through OpenRouter (which may have its own NIM pricing)

### Service 5: Claude Code

| Property | Value |
|----------|-------|
| **Connection** | Via OpenRouter MCP — use `chat` tool with Anthropic model IDs |
| **Model IDs** | `anthropic/claude-3.5-sonnet`, `anthropic/claude-3.5-haiku`, `anthropic/claude-3-opus` |
| **When to use** | Complex reasoning, code review, architecture decisions |
| **Cost** | Haiku ~$0.001/req, Sonnet ~$0.02/req, Opus ~$0.10/req |
| **Limitations** | 200K context window; Opus is expensive — use sparingly |

**Note:** Kilo Code itself runs on Claude. Using `chat` to call Claude via OpenRouter is like asking a second Claude for a second opinion. Useful for:
- Getting a fresh perspective (no conversation history bias)
- Running the same prompt through different Claude versions
- Parallel analysis with different system prompts

### Service 6: DigitalOcean

| Property | Value |
|----------|-------|
| **Connection** | MCP Server at [`digitalocean-server/index.js`](../../AppData/Roaming/Kilo-Code/MCP/digitalocean-server/index.js:1) |
| **API Token** | Stored in MCP settings (env: `DIGITALOCEAN_API_TOKEN`) |
| **When to use** | Infrastructure management — deploy, monitor, teardown |
| **Cost** | $8/mo base droplet + $1.60/mo backups = ~$9.60/mo |
| **Limitations** | Account droplet limit applies; API rate limits |

**Tools:**

| Tool | Parameters | Purpose |
|------|-----------|---------|
| `list_droplets` | `tag?` | List all VMs, optionally filtered by tag |
| `create_droplet` | `name`, `region`, `size`, `image`, `ssh_keys?`, `tags?`, `user_data?` | Create a new VM with optional cloud-init |
| `delete_droplet` | `droplet_id` | Destroy a VM by ID |
| `get_account` | none | Check account status, droplet limits |
| `list_apps` | none | List App Platform deployments |
| `list_databases` | none | List managed databases |

### Service 7: Orchestra Dashboard

| Property | Value |
|----------|-------|
| **Connection** | Local FastAPI server at http://127.0.0.1:8080 |
| **Source** | [`app/server.py`](app/server.py:1) |
| **When to use** | Visual overview, document browsing, plan tracking |
| **Cost** | Free (runs locally) |
| **Limitations** | Local only; no remote access without tunneling |

**Pages:**
- `/` — Dashboard overview (projects, services, documents)
- `/documents` — Browse all 42 markdown files from source repos
- `/plan` — Master plan phase tracker
- `/ai-services` — OpenRouter chat interface with model picker

---

## Section 3: Orchestration Patterns

### Pattern 1: Fan-Out (Parallel Analysis)

Send the same task to multiple models, compare results.

```mermaid
graph LR
    A[Your Request] --> B[Kilo Code]
    B --> C[chat - Claude Sonnet]
    B --> D[chat - GPT-4o]
    B --> E[chat - Llama 70B]
    C --> F[Compare Results]
    D --> F
    E --> F
    F --> G[Best Answer to You]
```

**When to use:** Architecture decisions, code review where you want multiple perspectives.

**How it works:**
1. I call `chat` three times with different model IDs
2. Each call requires your approval
3. I compare the responses and synthesize the best answer

**Cost:** ~$0.05 total (Sonnet $0.02 + GPT-4o $0.02 + Llama $0.01)

### Pattern 2: Pipeline (Chain Processing)

Cheap model preprocesses → expensive model finishes.

```mermaid
graph LR
    A[Raw Input] --> B[cheap_chat - simple]
    B --> C[Summarized/Cleaned]
    C --> D[chat - Claude Sonnet]
    D --> E[Final Output]
```

**When to use:** Processing large documents, analyzing logs, bulk data transformation.

**How it works:**
1. `cheap_chat` with `task_complexity: "simple"` handles the grunt work (Haiku at $0.001/req)
2. The cleaned/summarized output feeds into a smarter model
3. Expensive model only sees the distilled version — saves tokens

**Cost:** ~$0.005 (Haiku) + ~$0.02 (Sonnet) = ~$0.025 instead of ~$0.10 for Sonnet on raw input

### Pattern 3: Cost Cascade (Escalation)

Try the cheapest model first. Only escalate if quality is insufficient.

```mermaid
graph TD
    A[Task] --> B[cheap_chat - simple]
    B --> C{Good enough?}
    C -->|Yes| D[Done - cost $0.001]
    C -->|No| E[cheap_chat - standard]
    E --> F{Good enough?}
    F -->|Yes| G[Done - cost $0.004]
    F -->|No| H[cheap_chat - complex]
    H --> I[Done - cost $0.024]
```

**When to use:** Any task where you're unsure of required complexity.

**How it works:**
1. Start with Haiku (simple) — if the answer is good, stop
2. If not, try GPT-4o-mini (standard)
3. Only use Sonnet (complex) when the task genuinely needs it

### Pattern 4: Infrastructure-as-Code (AI Designs, MCP Deploys)

AI generates configuration → DigitalOcean MCP deploys it.

```mermaid
graph LR
    A[Describe what you need] --> B[Kilo Code architects]
    B --> C[Generate cloud-init YAML]
    C --> D[create_droplet with user_data]
    D --> E[Droplet provisioning]
    E --> F[list_droplets to verify]
```

**When to use:** Deploying new infrastructure, rebuilding servers.

**How it works:**
1. You describe what you need ("Ubuntu with Docker, Caddy, and the SSOT app")
2. I generate a cloud-init YAML (or use an existing one from [`sources/fixitfixit/infra/`](sources/fixitfixit/infra/cloud-init-phase1.yml:1))
3. I call `create_droplet` with the cloud-init as `user_data`
4. I call `list_droplets` to verify it came up

### Pattern 5: Self-Healing (Monitor + Rebuild)

Check infrastructure health → auto-rebuild if down.

```mermaid
graph TD
    A[list_droplets] --> B{Status check}
    B -->|active| C[All good]
    B -->|off/error| D[delete_droplet]
    D --> E[create_droplet - same config]
    E --> F[list_droplets - verify]
```

**When to use:** After outages, scheduled health checks.

**How it works:**
1. `list_droplets` — check status of all VMs
2. If a droplet shows `off` or is missing, trigger rebuild
3. `delete_droplet` (clean up the broken one)
4. `create_droplet` with the same cloud-init config
5. `list_droplets` to confirm it's back

**Note:** Every step requires your approval. This isn't autonomous — it's assisted.

### Pattern 6: Cost Audit (Cross-Service)

Check spending across all services in one sweep.

```mermaid
graph LR
    A[Cost check request] --> B[get_credits - OpenRouter]
    A --> C[get_account - DigitalOcean]
    B --> D[Combined report]
    C --> D
```

---

## Section 4: Concrete Workflow Examples

### Workflow 1: "Analyze All 42 Documents"

**Goal:** Summarize every document in the `sources/` directory.

| Step | Action | Tool | Cost |
|------|--------|------|------|
| 1 | Read each markdown file | Kilo Code `read_file` | Free |
| 2 | Summarize each with Haiku | `cheap_chat` × 42 (simple) | ~$0.042 |
| 3 | Collect all summaries | Kilo Code internal | Free |
| 4 | Synthesize master summary | `cheap_chat` (complex) | ~$0.02 |
| **Total** | | | **~$0.06** |

### Workflow 2: "Deploy the Dev Sandbox"

**Goal:** Stand up the circlescorner.xyz infrastructure.

| Step | Action | Tool |
|------|--------|------|
| 1 | Check current state | `list_droplets` |
| 2 | Check account limits | `get_account` |
| 3 | Generate cloud-init from existing template | Kilo Code reads [`cloud-init-phase1.yml`](sources/claude-handoff-5/cloud-init-phase1.yml:1) |
| 4 | Create the droplet | `create_droplet` (name: "sandbox-hub", region: "nyc3", size: "s-2vcpu-2gb", image: "ubuntu-24-04-x64", user_data: cloud-init) |
| 5 | Wait 2 minutes for provisioning | Manual wait |
| 6 | Verify it's running | `list_droplets` |
| 7 | Note the IP address | From list_droplets response |

### Workflow 3: "Build the SSOT MVP"

**Goal:** Go from spec to working code using mode orchestration.

| Step | Mode | Action |
|------|------|--------|
| 1 | Architect | Read [`MASTER.md`](sources/MVP-FutilitySSOT/docs/MASTER.md:1) spec, design component breakdown |
| 2 | Architect | Create implementation plan with file structure |
| 3 | Code | Implement FastAPI backend |
| 4 | Code | Implement frontend templates |
| 5 | Debug | Test endpoints, fix issues |
| 6 | Review | Review all code changes before commit |
| 7 | Orchestrator | Coordinate deployment via DigitalOcean MCP |

### Workflow 4: "How Much Am I Spending?"

**Goal:** Get a complete cost picture.

| Step | Action | Tool |
|------|--------|------|
| 1 | Check AI credits | `get_credits` |
| 2 | Check DO account | `get_account` |
| 3 | List active droplets | `list_droplets` |
| 4 | List active databases | `list_databases` |
| 5 | List active apps | `list_apps` |
| 6 | Calculate total | Kilo Code summarizes |

**Expected output:** "OpenRouter: $X.XX remaining. DigitalOcean: 1 droplet ($8/mo), 0 databases, 0 apps. Estimated monthly: $9.60 infra + ~$5 AI = ~$14.60/mo"

### Workflow 5: "Emergency Rebuild"

**Goal:** Server is down, rebuild from scratch.

| Step | Action | Tool |
|------|--------|------|
| 1 | Identify broken droplet | `list_droplets` |
| 2 | Delete it | `delete_droplet` (droplet_id from step 1) |
| 3 | Recreate with same config | `create_droplet` (same params + cloud-init) |
| 4 | Verify new droplet | `list_droplets` |
| 5 | Update DNS if IP changed | Manual (Cloudflare dashboard) or future MCP |

### Workflow 6: "Get a Second Opinion on Architecture"

**Goal:** Compare how different AI models would architect a feature.

| Step | Action | Tool |
|------|--------|------|
| 1 | Write the architecture question | You describe it |
| 2 | Ask Claude Sonnet | `chat` (model: "anthropic/claude-3.5-sonnet") |
| 3 | Ask GPT-4o | `chat` (model: "openai/gpt-4o") |
| 4 | Ask Llama 70B | `chat` (model: "nvidia/llama-3.1-nemotron-70b-instruct") |
| 5 | I compare and synthesize | Kilo Code analysis |

### Workflow 7: "Bulk Format Documentation"

**Goal:** Standardize formatting across all 42 docs.

| Step | Action | Tool | Cost |
|------|--------|------|------|
| 1 | Read each doc | Kilo Code `read_file` | Free |
| 2 | Send to Haiku for reformatting | `cheap_chat` × 42 (simple) | ~$0.042 |
| 3 | Review changes | Kilo Code shows diffs | Free |
| 4 | Apply approved changes | Kilo Code `write_to_file` | Free |

### Workflow 8: "Prototype a Feature Fast"

**Goal:** Quick prototype using cheap models, then refine with expensive ones.

| Step | Action | Tool |
|------|--------|------|
| 1 | Describe the feature | You explain |
| 2 | Get quick draft from GPT-4o-mini | `cheap_chat` (standard) |
| 3 | Refine with Sonnet | `chat` (model: "anthropic/claude-3.5-sonnet") |
| 4 | Implement in Code mode | Kilo Code writes files |
| 5 | Debug in Debug mode | Kilo Code troubleshoots |

### Workflow 9: "What Models Are Available?"

**Goal:** See what you can use and what it costs.

| Step | Action | Tool |
|------|--------|------|
| 1 | List all models | `list_models` (limit: 20) |
| 2 | Check your balance | `get_credits` |
| 3 | I recommend models for your budget | Kilo Code analysis |

### Workflow 10: "Scale Up for a Big Task"

**Goal:** Temporarily add compute for a heavy workload.

| Step | Action | Tool |
|------|--------|------|
| 1 | Create worker droplet | `create_droplet` (size: "s-4vcpu-8gb", tags: ["worker", "temporary"]) |
| 2 | Run the heavy task | SSH/terminal commands |
| 3 | Verify completion | Check output |
| 4 | Destroy worker | `delete_droplet` |
| 5 | Confirm cleanup | `list_droplets` |

---

## Section 5: What Madison Controls

### Human-in-the-Loop: Every Single Action

Kilo Code operates on an **explicit approval model**. Here's what that means in practice:

**Before any MCP tool executes, you see:**
```
┌─────────────────────────────────────────────┐
│  Kilo Code wants to use: create_droplet     │
│                                             │
│  Parameters:                                │
│    name: "sandbox-hub"                      │
│    region: "nyc3"                           │
│    size: "s-2vcpu-2gb"                      │
│    image: "ubuntu-24-04-x64"               │
│                                             │
│  [Allow]  [Deny]                            │
└─────────────────────────────────────────────┘
```

**You can:**
- ✅ **Allow** — The tool executes
- ❌ **Deny** — Nothing happens, I adjust my approach
- 🔍 **Inspect** — Read the parameters before deciding

### Budget Controls

| Limit | Amount | Enforcement |
|-------|--------|-------------|
| Daily AI spend | $5/day | Manual tracking via `get_credits` |
| Weekly AI spend | $25/week | Manual tracking |
| Monthly AI spend | $100/month | OpenRouter credit cap |
| Monthly infra | ~$10/month | DigitalOcean billing |

**How to check:** Ask me "How much have I spent?" and I'll call `get_credits` + `get_account`.

### The Confirm Screen Philosophy

From the SSOT design principles:

> **"Truth is compiled, not spoken."**

This means:
- I can propose anything — code, infrastructure, AI calls
- **Nothing becomes real until you approve it**
- The confirm screen is sacred — it's where proposals become actions
- You are the compiler; I am the source code

### What You Can Reject

| Action Type | Example | Your Power |
|-------------|---------|------------|
| AI model calls | `chat` with expensive model | Reject, ask for cheaper alternative |
| Infrastructure changes | `create_droplet` | Reject, modify parameters |
| File modifications | Writing code | Reject, request changes |
| Mode switches | Switching to Code mode | Reject, stay in current mode |
| Terminal commands | Running scripts | Reject, inspect first |

### Emergency Stop

At any point:
1. **Close the Kilo Code chat** — All pending operations stop
2. **Deny any tool call** — That specific action is cancelled
3. **Say "stop"** — I halt my current plan and wait for instructions

---

## Section 6: Current Capabilities vs. Future Capabilities

### ✅ Works RIGHT NOW (After VS Code Restart)

| Capability | How | Status |
|------------|-----|--------|
| Chat with 200+ AI models | `chat` via OpenRouter MCP | ✅ Ready |
| Cost-optimized AI routing | `cheap_chat` via OpenRouter MCP | ✅ Ready |
| Check AI credit balance | `get_credits` via OpenRouter MCP | ✅ Ready |
| Browse available models | `list_models` via OpenRouter MCP | ✅ Ready |
| List DigitalOcean droplets | `list_droplets` via DO MCP | ✅ Ready |
| Create droplets with cloud-init | `create_droplet` via DO MCP | ✅ Ready |
| Delete droplets | `delete_droplet` via DO MCP | ✅ Ready |
| Check DO account status | `get_account` via DO MCP | ✅ Ready |
| List App Platform apps | `list_apps` via DO MCP | ✅ Ready |
| List managed databases | `list_databases` via DO MCP | ✅ Ready |
| Mode switching | Architect/Code/Debug/Review/Orchestrator | ✅ Built-in |
| File read/write/edit | Kilo Code native tools | ✅ Built-in |
| Terminal commands | Kilo Code native tools | ✅ Built-in |
| Dashboard UI | http://127.0.0.1:8080 | ✅ Running |
| Document browsing | Dashboard `/documents` page | ✅ Running |
| Plan tracking | Dashboard `/plan` page | ✅ Running |

### 🔧 Needs Additional Setup

| Capability | What's Needed | Difficulty |
|------------|--------------|------------|
| **NVIDIA NIM direct API** | Get free API key from https://build.nvidia.com, add as MCP server or env var | Easy — 10 min |
| **Cloudflare management** | Build Cloudflare MCP server (DNS, SSL, Access rules) | Medium — 2-3 hours |
| **GitHub integration** | Kilo Code has built-in Git; could add GitHub MCP for PRs/issues | Optional — Git works fine |
| **Cost tracking automation** | Build into dashboard: poll `get_credits` + DO billing API on schedule | Medium — add to dashboard |
| **Automated health checks** | Cron-style `list_droplets` polling with alerts | Medium — needs scheduler |
| **Multi-droplet orchestration** | Extend DO MCP with VPC, firewall, load balancer tools | Medium — extend existing server |
| **Secrets management** | Currently in MCP settings JSON; could use DO Vault or env files | Low priority |

### 🔮 Future Possibilities

| Capability | Description |
|------------|-------------|
| **Auto-scaling** | Monitor droplet CPU → spawn workers → destroy when idle |
| **CI/CD pipeline** | GitHub push → Kilo Code reviews → auto-deploy via DO MCP |
| **Cost optimizer** | Track per-model costs over time, auto-adjust routing thresholds |
| **Multi-project orchestration** | Manage Dev Sandbox + SSOT + future projects from one dashboard |
| **Voice control** | Integrate with speech-to-text for hands-free orchestration |

---

## Section 7: The Orchestrator's Playbook

### Quick Reference Card

| "I want to..." | Use this | Command/Tool |
|----------------|----------|-------------|
| Chat with a specific AI model | OpenRouter MCP | `chat` with model ID |
| Analyze something cheaply | OpenRouter MCP | `cheap_chat` with `task_complexity: "simple"` |
| Get a thorough analysis | OpenRouter MCP | `cheap_chat` with `task_complexity: "complex"` |
| Compare multiple AI opinions | OpenRouter MCP | `chat` × N with different models |
| Check my AI spending | OpenRouter MCP | `get_credits` |
| See what models exist | OpenRouter MCP | `list_models` |
| See my running servers | DigitalOcean MCP | `list_droplets` |
| Deploy a new server | DigitalOcean MCP | `create_droplet` |
| Tear down a server | DigitalOcean MCP | `delete_droplet` |
| Check my DO account | DigitalOcean MCP | `get_account` |
| Plan a feature | Kilo Code | Switch to Architect mode |
| Write code | Kilo Code | Switch to Code mode |
| Fix a bug | Kilo Code | Switch to Debug mode |
| Review changes | Kilo Code | Switch to Review mode |
| Coordinate a big task | Kilo Code | Switch to Orchestrator mode |
| View the dashboard | Browser | http://127.0.0.1:8080 |
| Browse all documents | Browser | http://127.0.0.1:8080/documents |
| Track the master plan | Browser | http://127.0.0.1:8080/plan |

### Model Selection Cheat Sheet

| Task Type | Best Model | Via | Cost |
|-----------|-----------|-----|------|
| Summarize a document | Claude 3.5 Haiku | `cheap_chat` simple | ~$0.001 |
| Format/clean text | Claude 3.5 Haiku | `cheap_chat` simple | ~$0.001 |
| General coding question | GPT-4o-mini | `cheap_chat` standard | ~$0.003 |
| Write a function | GPT-4o-mini | `cheap_chat` standard | ~$0.003 |
| Architecture decision | Claude 3.5 Sonnet | `cheap_chat` complex | ~$0.02 |
| Complex code review | Claude 3.5 Sonnet | `cheap_chat` complex | ~$0.02 |
| Creative writing | GPT-4o | `chat` with model ID | ~$0.02 |
| Math/reasoning | Claude 3 Opus or o1 | `chat` with model ID | ~$0.10 |
| Bulk processing (42 docs) | Claude 3.5 Haiku | `cheap_chat` simple × 42 | ~$0.042 |

### Emergency Procedures

#### Server Down
```
1. "List my droplets"          → list_droplets
2. "Delete the broken one"     → delete_droplet (ID from step 1)
3. "Recreate it"               → create_droplet (same config)
4. "Verify it's up"            → list_droplets
5. Update DNS if IP changed    → Cloudflare dashboard (manual)
```

#### Over Budget
```
1. "Check my credits"          → get_credits
2. "Check my DO account"       → get_account
3. "List all droplets"         → list_droplets
4. Delete any unnecessary      → delete_droplet
5. Switch to cheaper models    → Use cheap_chat with "simple"
```

#### Something Went Wrong
```
1. Deny any pending tool calls
2. Say "stop" to halt current plan
3. Switch to Debug mode
4. Describe what happened
5. I'll investigate without making changes
```

### Common Command Patterns

**Start of day:**
> "Check my credits and list my droplets"

**Before a big task:**
> "How much would it cost to analyze all 42 documents with Haiku?"

**Deploy infrastructure:**
> "Create a droplet called sandbox-hub in nyc3, Ubuntu 24.04, 2GB RAM, with this cloud-init..."

**Get a second opinion:**
> "Ask GPT-4o what it thinks about this architecture, then ask Claude Sonnet the same question"

**End of day:**
> "Check my spending today and list any running droplets I should shut down"

---

## Appendix: File Locations

| File | Purpose |
|------|---------|
| [`ORCHESTRATION-FRAMEWORK.md`](ORCHESTRATION-FRAMEWORK.md) | This document |
| [`MASTER-PLAN-FINAL.md`](MASTER-PLAN-FINAL.md:1) | 9-phase consolidated roadmap |
| [`SETUP-COMPLETE.md`](SETUP-COMPLETE.md:1) | Setup verification and status |
| [`INVENTORY.md`](INVENTORY.md:1) | Source repo catalog and overlap analysis |
| [`README.md`](README.md:1) | Project overview |
| [`app/server.py`](app/server.py:1) | Dashboard FastAPI server |
| `C:\Users\MM00051940\AppData\Roaming\Kilo-Code\MCP\openrouter-server\` | OpenRouter MCP server |
| `C:\Users\MM00051940\AppData\Roaming\Kilo-Code\MCP\digitalocean-server\` | DigitalOcean MCP server |
| `C:\Users\MM00051940\.kilocode\globalStorage\kilo code.kilo-code\settings\mcp_settings.json` | MCP configuration |
