"""
Orchestra — Central Control Panel
A local web UI for managing all projects, AI services, and plans.
"""
import os
import json
import glob
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import httpx
import markdown

BASE_DIR = Path(__file__).resolve().parent.parent
SOURCES_DIR = BASE_DIR / "sources"

# Config
OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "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")
DO_TOKEN = os.environ.get("DO_API_TOKEN", "dop_v1_a52db71ffd69f8fb1c6626e05f72a3705eb301a72a4ae1f371289520b75a4e48")

app = FastAPI(title="Orchestra Control Panel")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "app" / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


def scan_documents():
    """Scan all source repos for markdown documents."""
    docs = []
    for md_file in SOURCES_DIR.rglob("*.md"):
        rel = md_file.relative_to(BASE_DIR)
        repo = md_file.relative_to(SOURCES_DIR).parts[0] if md_file.is_relative_to(SOURCES_DIR) else "unknown"
        docs.append({
            "path": str(rel),
            "name": md_file.name,
            "repo": repo,
            "size": md_file.stat().st_size,
            "modified": datetime.fromtimestamp(md_file.stat().st_mtime).isoformat(),
        })
    # Also scan root
    for md_file in BASE_DIR.glob("*.md"):
        docs.append({
            "path": str(md_file.relative_to(BASE_DIR)),
            "name": md_file.name,
            "repo": "orchestra",
            "size": md_file.stat().st_size,
            "modified": datetime.fromtimestamp(md_file.stat().st_mtime).isoformat(),
        })
    return sorted(docs, key=lambda d: d["repo"])


def get_projects():
    """Get project status overview."""
    return [
        {
            "name": "Infrastructure (fixitfixit)",
            "repo": "circlescorner/fixitfixit",
            "status": "planning",
            "description": "Dev Sandbox on DigitalOcean — hub + workers + Caddy + auth",
            "phase": "Phase 1: Deploy",
            "color": "#f59e0b",
        },
        {
            "name": "Futility's SSOT Engine",
            "repo": "circlescorner/MVP-FutilitySSOT",
            "status": "spec-complete",
            "description": "Factory knowledge management — capture, verify, publish truth",
            "phase": "Phase 1: Foundation",
            "color": "#8b5cf6",
        },
        {
            "name": "Sandbox Network",
            "repo": "circlescorner/sandbox",
            "status": "code-exists",
            "description": "Secure sandbox with FastAPI orchestrator + Docker isolation",
            "phase": "Merge into Infrastructure",
            "color": "#06b6d4",
        },
        {
            "name": "neo-demo",
            "repo": "Square-Tooth-Monekys/neo_demo",
            "status": "exploring",
            "description": "Work project — employee onboarding bot (joining team)",
            "phase": "Explore & Learn",
            "color": "#10b981",
        },
        {
            "name": "Orchestra (this)",
            "repo": "local",
            "status": "active",
            "description": "Central orchestration — consolidate all projects into one plan",
            "phase": "Building Now",
            "color": "#ef4444",
        },
    ]


def get_ai_services():
    """Get AI service status."""
    return [
        {"name": "Kilo Code", "status": "active", "role": "Orchestrator", "cost": "$0/mo (included)", "icon": "🤖"},
        {"name": "OpenRouter", "status": "configured", "role": "AI Model Gateway", "cost": "~$20-30/mo", "icon": "🌐"},
        {"name": "NVIDIA NIM", "status": "available", "role": "Free Bulk Tasks", "cost": "$0 (free tier)", "icon": "🟢"},
        {"name": "DigitalOcean", "status": "configured", "role": "Infrastructure", "cost": "~$10/mo", "icon": "🌊"},
        {"name": "Claude (via OR)", "status": "available", "role": "Complex Reasoning", "cost": "via OpenRouter", "icon": "🧠"},
        {"name": "GPT-4 (via OR)", "status": "available", "role": "General Tasks", "cost": "via OpenRouter", "icon": "💬"},
    ]


def get_master_plan():
    """Get the consolidated phase plan."""
    return [
        {"phase": 0, "name": "Organize", "status": "in-progress", "tasks": [
            {"task": "Clone all repos into orchestra workspace", "done": True},
            {"task": "Read and catalog all documents", "done": True},
            {"task": "Read Claude handoff documents", "done": True},
            {"task": "Build orchestra control panel (this UI)", "done": False},
            {"task": "Set up OpenRouter MCP server", "done": False},
            {"task": "Set up DigitalOcean MCP server", "done": False},
            {"task": "Clean up GitHub repos (archive/quarantine)", "done": False},
        ]},
        {"phase": 1, "name": "Infrastructure", "status": "pending", "tasks": [
            {"task": "Complete Cloudflare setup", "done": False},
            {"task": "Deploy minimal cloud-init to DO", "done": False},
            {"task": "Verify circlescorner.xyz loads", "done": False},
            {"task": "Set up Portainer for container management", "done": False},
            {"task": "Web terminal (ttyd) accessible", "done": False},
        ]},
        {"phase": 2, "name": "SSOT MVP", "status": "pending", "tasks": [
            {"task": "Flask app for change requests", "done": False},
            {"task": "OpenRouter API integration for interpretation", "done": False},
            {"task": "Confirm screen (human gate)", "done": False},
            {"task": "Git commit + PR automation", "done": False},
            {"task": "SQLite audit log", "done": False},
        ]},
        {"phase": 3, "name": "Auth & Dashboard", "status": "pending", "tasks": [
            {"task": "Authelia + Face ID (WebAuthn)", "done": False},
            {"task": "Custom dashboard replacing Portainer", "done": False},
            {"task": "Mobile-responsive UI", "done": False},
        ]},
        {"phase": 4, "name": "neo-demo Exploration", "status": "pending", "tasks": [
            {"task": "Clone and analyze neo-demo codebase", "done": False},
            {"task": "Understand architecture and tech stack", "done": False},
            {"task": "Identify contribution opportunities", "done": False},
        ]},
    ]


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "projects": get_projects(),
        "ai_services": get_ai_services(),
        "plan": get_master_plan(),
        "doc_count": len(scan_documents()),
    })


@app.get("/documents", response_class=HTMLResponse)
async def documents_page(request: Request):
    docs = scan_documents()
    return templates.TemplateResponse("documents.html", {
        "request": request,
        "documents": docs,
    })


@app.get("/api/doc/{path:path}")
async def read_document(path: str):
    """Read and render a markdown document."""
    full_path = BASE_DIR / path
    if not full_path.exists() or not str(full_path).endswith(".md"):
        return JSONResponse({"error": "Not found"}, status_code=404)
    content = full_path.read_text(encoding="utf-8", errors="replace")
    html = markdown.markdown(content, extensions=["tables", "fenced_code", "toc"])
    return JSONResponse({"content": html, "raw": content, "path": path})


@app.get("/plan", response_class=HTMLResponse)
async def plan_page(request: Request):
    return templates.TemplateResponse("plan.html", {
        "request": request,
        "plan": get_master_plan(),
    })


@app.get("/ai", response_class=HTMLResponse)
async def ai_page(request: Request):
    return templates.TemplateResponse("ai_services.html", {
        "request": request,
        "services": get_ai_services(),
    })


@app.get("/api/openrouter/models")
async def openrouter_models():
    """Fetch available models from OpenRouter."""
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(
                "https://openrouter.ai/api/v1/models",
                headers={"Authorization": f"Bearer {OPENROUTER_KEY}"},
                timeout=10,
            )
            data = resp.json()
            # Return top models by popularity
            models = data.get("data", [])[:50]
            return JSONResponse({"models": [{"id": m["id"], "name": m.get("name", m["id"])} for m in models]})
        except Exception as e:
            return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/api/openrouter/credits")
async def openrouter_credits():
    """Check OpenRouter credit balance."""
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(
                "https://openrouter.ai/api/v1/auth/key",
                headers={"Authorization": f"Bearer {OPENROUTER_KEY}"},
                timeout=10,
            )
            return JSONResponse(resp.json())
        except Exception as e:
            return JSONResponse({"error": str(e)}, status_code=500)


@app.post("/api/openrouter/chat")
async def openrouter_chat(request: Request):
    """Send a message to OpenRouter."""
    body = await request.json()
    model = body.get("model", "anthropic/claude-3.5-haiku")
    messages = body.get("messages", [])
    
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {OPENROUTER_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "messages": messages,
                },
                timeout=60,
            )
            return JSONResponse(resp.json())
        except Exception as e:
            return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/api/digitalocean/droplets")
async def do_droplets():
    """List DigitalOcean droplets."""
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(
                "https://api.digitalocean.com/v2/droplets",
                headers={"Authorization": f"Bearer {DO_TOKEN}"},
                timeout=10,
            )
            return JSONResponse(resp.json())
        except Exception as e:
            return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/api/digitalocean/account")
async def do_account():
    """Get DigitalOcean account info."""
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(
                "https://api.digitalocean.com/v2/account",
                headers={"Authorization": f"Bearer {DO_TOKEN}"},
                timeout=10,
            )
            return JSONResponse(resp.json())
        except Exception as e:
            return JSONResponse({"error": str(e)}, status_code=500)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8080)
